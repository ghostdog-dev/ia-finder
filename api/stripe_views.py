import json
import logging
import stripe
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import User, Formation

logger = logging.getLogger(__name__)

# URL frontend pour les redirections de checkout
FRONTEND_URL = settings.FRONTEND_URL or 'http://localhost:3000'

# Abonnement gratuit attribué à chaque nouvel utilisateur
FREE_SUBSCRIPTION_PRICE_ID = settings.STRIPE_FREE_SUBSCRIPTION_PRICE_ID


@require_http_methods(["POST"])
def create_checkout_session(request):
    """
    Create a Stripe Checkout Session for a formation purchase.

    Uses Django session auth + CSRF protection.
    
    Expected POST body:
    {
        "stripe_price_id": "price_xxx"
    }
    
    Returns:
    {
        "checkout_url": "https://checkout.stripe.com/..."
    }
    """
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Veuillez vous connecter'}, status=401)
    
    # Check if Stripe API key is configured and set it
    if not settings.STRIPE_API_KEY:
        logger.error('STRIPE_API_KEY is not configured')
        return JsonResponse({'error': 'Erreur de configuration du service de paiement'}, status=500)
    
    # Configure Stripe API key (doit être fait à chaque requête pour être sûr)
    stripe.api_key = settings.STRIPE_API_KEY
    
    try:
        # Parse request body
        data = json.loads(request.body)
        stripe_price_id = data.get('stripe_price_id')
        
        if not stripe_price_id:
            return JsonResponse({'error': 'Identifiant de prix requis'}, status=400)
        
        # Verify the formation exists with this price_id
        formation = Formation.objects.filter(stripe_price_id=stripe_price_id, is_active=True).first()
        if not formation:
            return JsonResponse({'error': 'Formation introuvable'}, status=404)
        
        # Check if user already purchased this formation
        user = request.user
        if stripe_price_id in user.purchased_price_ids:
            return JsonResponse({'error': 'Vous avez déjà acheté cette formation'}, status=400)
        
        # Verify the price exists in Stripe (optional check, but helps catch errors early)
        try:
            stripe.Price.retrieve(stripe_price_id)
        except stripe.error.InvalidRequestError as e:
            if 'No such price' in str(e):
                logger.error(f'Prix non trouvé dans Stripe: {stripe_price_id}')
                return JsonResponse({'error': 'Cette formation n\'est pas disponible à l\'achat pour le moment.'}, status=400)
            raise
        
        # Get or create Stripe Customer
        stripe_customer_id = user.stripe_customer_id
        
        if not stripe_customer_id:
            # Create a new Stripe Customer
            customer = stripe.Customer.create(
                email=user.email,
                name=f"{user.first_name} {user.last_name}".strip() or user.email,
                metadata={
                    'user_id': str(user.id),
                    'email': user.email,
                }
            )
            stripe_customer_id = customer.id
            
            # Save the customer ID to the user
            user.stripe_customer_id = stripe_customer_id
            user.save(update_fields=['stripe_customer_id'])
        
        # Create Checkout Session
        checkout_session = stripe.checkout.Session.create(
            customer=stripe_customer_id,
            payment_method_types=['card'],
            line_items=[
                {
                    'price': stripe_price_id,
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url=f'{FRONTEND_URL}/mes-formations?payment=success',
            cancel_url=f'{FRONTEND_URL}/formation?payment=cancelled',
            metadata={
                'user_id': str(user.id),
                'stripe_price_id': stripe_price_id,
                'formation_id': str(formation.id),
            },
        )
        
        return JsonResponse({'checkout_url': checkout_session.url})
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Requête invalide'}, status=400)
    except stripe.error.InvalidRequestError as e:
        # Erreur spécifique pour les prix invalides
        error_message = str(e)
        if 'No such price' in error_message or 'resource_missing' in error_message:
            logger.error(f'Prix invalide: {stripe_price_id} - {error_message}')
            return JsonResponse({'error': 'Cette formation n\'est pas disponible à l\'achat pour le moment.'}, status=400)
        logger.error(f'InvalidRequestError: {error_message}')
        return JsonResponse({'error': 'Erreur lors du traitement du paiement. Veuillez réessayer.'}, status=500)
    except stripe.error.StripeError as e:
        # Log l'erreur côté serveur mais ne pas l'exposer au client
        logger.error(f'{type(e).__name__}: {str(e)}')
        return JsonResponse({'error': 'Erreur lors du traitement du paiement. Veuillez réessayer.'}, status=500)
    except Exception as e:
        # Log l'erreur côté serveur mais ne pas l'exposer au client
        logger.error(f'{type(e).__name__}: {str(e)}')
        return JsonResponse({'error': 'Une erreur est survenue. Veuillez réessayer.'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def create_guest_checkout_session(request):
    """
    Create a Stripe Checkout Session for a guest (unauthenticated) user.

    Stripe collects the email during checkout. The webhook will create or
    merge the account automatically after payment.

    Expected POST body:
    {
        "stripe_price_id": "price_xxx"
    }
    """
    if not settings.STRIPE_API_KEY:
        logger.error('STRIPE_API_KEY is not configured')
        return JsonResponse({'error': 'Erreur de configuration du service de paiement'}, status=500)

    stripe.api_key = settings.STRIPE_API_KEY

    try:
        data = json.loads(request.body)
        stripe_price_id = data.get('stripe_price_id')

        if not stripe_price_id:
            return JsonResponse({'error': 'Identifiant de prix requis'}, status=400)

        formation = Formation.objects.filter(stripe_price_id=stripe_price_id, is_active=True).first()
        if not formation:
            return JsonResponse({'error': 'Formation introuvable'}, status=404)

        # If user happens to be authenticated, delegate to normal flow
        if request.user.is_authenticated:
            if stripe_price_id in request.user.purchased_price_ids:
                return JsonResponse({'error': 'Vous avez déjà acheté cette formation'}, status=400)

        try:
            stripe.Price.retrieve(stripe_price_id)
        except stripe.error.InvalidRequestError as e:
            if 'No such price' in str(e):
                logger.error(f'Prix non trouvé dans Stripe: {stripe_price_id}')
                return JsonResponse({'error': "Cette formation n'est pas disponible à l'achat pour le moment."}, status=400)
            raise

        # Build metadata
        metadata = {
            'stripe_price_id': stripe_price_id,
            'formation_id': str(formation.id),
            'is_guest': 'true',
        }

        # If user is authenticated, include user_id for a direct link
        session_kwargs = {
            'payment_method_types': ['card'],
            'line_items': [{'price': stripe_price_id, 'quantity': 1}],
            'mode': 'payment',
            'success_url': f'{FRONTEND_URL}/mes-formations?payment=success',
            'cancel_url': f'{FRONTEND_URL}/formation?payment=cancelled',
            'metadata': metadata,
        }

        if request.user.is_authenticated:
            user = request.user
            metadata['user_id'] = str(user.id)
            metadata['is_guest'] = 'false'

            # Reuse or create Stripe customer
            if not user.stripe_customer_id:
                customer = stripe.Customer.create(
                    email=user.email,
                    name=f"{user.first_name} {user.last_name}".strip() or user.email,
                    metadata={'user_id': str(user.id), 'email': user.email},
                )
                user.stripe_customer_id = customer.id
                user.save(update_fields=['stripe_customer_id'])

            session_kwargs['customer'] = user.stripe_customer_id
        else:
            # Guest: let Stripe collect the email
            session_kwargs['customer_creation'] = 'always'
            session_kwargs['customer_email'] = None  # Stripe will ask

        checkout_session = stripe.checkout.Session.create(**session_kwargs)
        return JsonResponse({'checkout_url': checkout_session.url})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Requête invalide'}, status=400)
    except stripe.error.StripeError as e:
        logger.error(f'{type(e).__name__}: {str(e)}')
        return JsonResponse({'error': 'Erreur lors du traitement du paiement. Veuillez réessayer.'}, status=500)
    except Exception as e:
        logger.error(f'{type(e).__name__}: {str(e)}')
        return JsonResponse({'error': 'Une erreur est survenue. Veuillez réessayer.'}, status=500)


def _handle_checkout_completed(session):
    """
    Handle checkout.session.completed event.

    Two flows:
    - Authenticated (user_id in metadata): add purchase to existing user.
    - Guest (is_guest='true'): find user by email or create a new account,
      then add purchase.
    """
    metadata = session.get('metadata', {})
    stripe_price_id = metadata.get('stripe_price_id')
    is_guest = metadata.get('is_guest') == 'true'
    user_id = metadata.get('user_id')

    if not stripe_price_id:
        logger.error('Missing stripe_price_id in checkout metadata')
        return HttpResponse('Missing metadata', status=400)

    # --- Authenticated flow ---
    if user_id and not is_guest:
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            logger.error(f'User not found: {user_id}')
            return HttpResponse('User not found', status=404)

        _grant_formation_access(user, stripe_price_id, session)
        return HttpResponse('OK', status=200)

    # --- Guest flow ---
    customer_email = (
        session.get('customer_details', {}).get('email')
        or session.get('customer_email')
    )

    if not customer_email:
        logger.error('Guest checkout but no email found in session')
        return HttpResponse('Missing email', status=400)

    customer_email = customer_email.lower().strip()
    stripe_customer_id = session.get('customer')

    # Try to find existing user with this email
    user = User.objects.filter(email__iexact=customer_email).first()

    if user:
        # Merge: existing account, just add the purchase
        logger.info(f'Guest checkout merged with existing account: {customer_email}')
        if stripe_customer_id and not user.stripe_customer_id:
            user.stripe_customer_id = stripe_customer_id
            user.save(update_fields=['stripe_customer_id'])
    else:
        # Create new account
        customer_name = session.get('customer_details', {}).get('name', '')
        user = _create_guest_account(customer_email, stripe_customer_id, customer_name)
        logger.info(f'Guest account created: {customer_email}')

        # Send welcome email
        _send_guest_welcome_email(customer_email)

    _grant_formation_access(user, stripe_price_id, session)
    return HttpResponse('OK', status=200)


def _grant_formation_access(user, stripe_price_id, session):
    """Add stripe_price_id to user.purchased_price_ids if not already present."""
    if stripe_price_id not in (user.purchased_price_ids or []):
        user.purchased_price_ids.append(stripe_price_id)
        user.save(update_fields=['purchased_price_ids'])
        logger.info(f'Formation purchased: user={user.email}, price_id={stripe_price_id}')


def _create_guest_account(email, stripe_customer_id=None, full_name=''):
    """Create a new user account from a guest checkout email."""
    base_username = email.split('@')[0]
    username = base_username
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base_username}_{counter}"
        counter += 1

    # Split "Prénom Nom" into first_name / last_name
    parts = full_name.strip().split(None, 1) if full_name else []
    first_name = parts[0] if parts else ''
    last_name = parts[1] if len(parts) > 1 else ''

    user = User.objects.create_user(
        username=username,
        email=email,
        password=None,  # unusable password — must reset via email
        first_name=first_name,
        last_name=last_name,
        active_subscription_price_ids=[FREE_SUBSCRIPTION_PRICE_ID],
    )
    user.set_unusable_password()

    if stripe_customer_id:
        user.stripe_customer_id = stripe_customer_id

    user.save()

    # Add to Brevo contact list
    from .services.brevo_service import add_contact_to_list
    add_contact_to_list(email)

    return user


def _send_guest_welcome_email(email):
    """Send a welcome email to a guest who just purchased a formation."""
    import sib_api_v3_sdk
    from sib_api_v3_sdk.rest import ApiException

    api_key = getattr(settings, 'BREVO_API_KEY', '')
    if not api_key:
        logger.warning('BREVO_API_KEY not configured — skipping welcome email')
        return

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = api_key
    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))

    login_url = f"{FRONTEND_URL}/connexion"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; padding: 40px 20px;">
      <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; padding: 40px; box-shadow: 0 4px 24px rgba(0,0,0,0.08);">
        <div style="text-align: center; margin-bottom: 32px;">
          <h1 style="background: linear-gradient(to right, #3b82f6, #6366f1); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 28px; margin: 0;">{settings.BREVO_SENDER_NAME}</h1>
        </div>
        <h2 style="color: #1f2937; font-size: 20px; margin-bottom: 16px;">Merci pour votre achat !</h2>
        <p style="color: #6b7280; line-height: 1.6;">
          Votre formation est prête. Un compte a été créé automatiquement avec votre adresse email <strong>{email}</strong>.
        </p>
        <p style="color: #6b7280; line-height: 1.6;">
          Pour accéder à votre formation, connectez-vous en utilisant le bouton "Mot de passe oublié" pour définir votre mot de passe :
        </p>
        <div style="text-align: center; margin: 24px 0;">
          <a href="{login_url}" style="display: inline-block; padding: 14px 32px; background: linear-gradient(to right, #3b82f6, #6366f1); color: white; text-decoration: none; border-radius: 12px; font-weight: 600; font-size: 16px;">
            Accéder à ma formation
          </a>
        </div>
        <p style="color: #9ca3af; font-size: 13px; margin-top: 24px;">
          Cliquez sur "Mot de passe oublié" sur la page de connexion pour définir votre mot de passe et accéder à votre espace.
        </p>
      </div>
    </body>
    </html>
    """

    send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
        to=[sib_api_v3_sdk.SendSmtpEmailTo(email=email)],
        sender=sib_api_v3_sdk.SendSmtpEmailSender(
            name=settings.BREVO_SENDER_NAME,
            email=settings.BREVO_SENDER_EMAIL,
        ),
        subject=f"Votre formation est prête — {settings.BREVO_SENDER_NAME}",
        html_content=html_content,
    )

    try:
        api_instance.send_transac_email(send_smtp_email)
        logger.info(f"Welcome email sent to guest: {email}")
    except ApiException as e:
        logger.error(f"Failed to send guest welcome email: {e}")


@csrf_exempt
@require_http_methods(["POST"])
def stripe_webhook(request):
    """
    Handle Stripe webhook events.

    Listens for:
    - checkout.session.completed: Grant access to purchased formation
    - checkout.session.expired: Log only
    """
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    if not webhook_secret:
        return HttpResponse('Webhook secret not configured', status=500)

    stripe.api_key = settings.STRIPE_API_KEY

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except ValueError:
        logger.warning('Stripe webhook: invalid payload')
        return HttpResponse('Invalid payload', status=400)
    except stripe.error.SignatureVerificationError:
        logger.warning('Stripe webhook: invalid signature')
        return HttpResponse('Invalid signature', status=400)

    event_type = event['type']
    # Convert StripeObject to plain dict so .get() works everywhere
    data_object = event['data']['object'].to_dict()

    if event_type == 'checkout.session.completed':
        return _handle_checkout_completed(data_object)

    elif event_type == 'checkout.session.expired':
        metadata = data_object.get('metadata', {})
        logger.info(f'Checkout expired: user_id={metadata.get("user_id")}, price_id={metadata.get("stripe_price_id")}')
        return HttpResponse('OK', status=200)

    logger.info(f'Unhandled event type: {event_type}')
    return HttpResponse('OK', status=200)
