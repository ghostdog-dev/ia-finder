from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.socialaccount.models import SocialAccount
from allauth.core.exceptions import ImmediateHttpResponse
from django.db import IntegrityError
from django.http import HttpResponseRedirect
from django.conf import settings
from django.contrib.auth import login, get_user_model
import uuid
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


# Renvoie l'URL frontend avec le paramètre de succès d'authentification
def _frontend_redirect():
    url = getattr(settings, 'FRONTEND_URL', '') or '/'
    sep = '&' if '?' in url else '?'
    return f"{url}{sep}auth=success"


def _login_and_redirect(request, user):
    """Login l'utilisateur et lève ImmediateHttpResponse vers le frontend."""
    login(request, user, backend='allauth.account.auth_backends.AuthenticationBackend')
    raise ImmediateHttpResponse(HttpResponseRedirect(_frontend_redirect()))


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):

    # ------------------------------------------------------------------
    # pre_social_login : appelé AVANT que AllAuth ne tente de sauvegarder
    # ------------------------------------------------------------------
    def pre_social_login(self, request, sociallogin):
        logger.info("[ADAPTER] pre_social_login called")
        logger.info(f"[ADAPTER] provider={sociallogin.account.provider!r} uid={sociallogin.account.uid!r} is_existing={sociallogin.is_existing}")

        # 1. Corriger le provider (AllAuth 0.56+ peut utiliser le client_id)
        if sociallogin.account.provider and len(sociallogin.account.provider) > 30:
            sociallogin.account.provider = 'google'

        # 2. AllAuth a trouvé le SocialAccount → rien à faire
        if sociallogin.is_existing:
            logger.info("[ADAPTER] is_existing=True, AllAuth gère le login")
            return

        uid = sociallogin.account.uid
        email = (
            sociallogin.account.extra_data.get('email', '')
            or getattr(sociallogin.user, 'email', '')
        )
        logger.info(f"[ADAPTER] uid={uid!r} email={email!r}")

        # 3. Chercher un SocialAccount existant par uid (provider 'google')
        existing_sa = SocialAccount.objects.filter(uid=uid, provider='google').first()
        if not existing_sa and uid:
            # Chercher aussi sans filtre provider (au cas où le provider stocké serait différent)
            existing_sa = SocialAccount.objects.filter(uid=uid).first()

        if existing_sa:
            logger.info(f"[ADAPTER] SocialAccount existant trouvé id={existing_sa.id} user_id={existing_sa.user_id}")
            # Mettre à jour extra_data avec les tokens frais
            existing_sa.extra_data = sociallogin.account.extra_data
            if existing_sa.provider != 'google':
                existing_sa.provider = 'google'
            existing_sa.save(update_fields=['extra_data', 'provider'])
            # Rattacher au sociallogin pour qu'AllAuth ne crée rien
            # (is_existing devient True automatiquement car existing_sa a un pk)
            sociallogin.account = existing_sa
            _login_and_redirect(request, existing_sa.user)

        # 4. Pas de SocialAccount → chercher un User par email
        if not email:
            logger.info("[ADAPTER] Pas d'email, AllAuth va créer le user")
            return

        try:
            existing_user = User.objects.get(email=email)
        except User.DoesNotExist:
            logger.info("[ADAPTER] User introuvable, AllAuth va le créer")
            return
        except User.MultipleObjectsReturned:
            existing_user = User.objects.filter(email=email).first()

        logger.info(f"[ADAPTER] User existant trouvé id={existing_user.id}")

        # Créer le SocialAccount lié à cet utilisateur
        try:
            sa = SocialAccount.objects.create(
                user=existing_user,
                provider='google',
                uid=uid,
                extra_data=sociallogin.account.extra_data,
            )
        except IntegrityError:
            # Race condition ou doublon inattendu → récupérer l'existant
            logger.warning("[ADAPTER] IntegrityError dans create, récupération existant")
            sa = SocialAccount.objects.filter(uid=uid, provider='google').first()
            if sa:
                sa.extra_data = sociallogin.account.extra_data
                sa.save(update_fields=['extra_data'])
            else:
                sa = SocialAccount.objects.filter(uid=uid).first()

        if sa:
            sociallogin.account = sa
            _login_and_redirect(request, sa.user)

    # ------------------------------------------------------------------
    # is_open_for_signup
    # ------------------------------------------------------------------
    def is_open_for_signup(self, request, sociallogin):
        return True

    # ------------------------------------------------------------------
    # save_user : appelé quand AllAuth crée un nouvel utilisateur Google
    # ------------------------------------------------------------------
    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)

        # Attribuer l'abonnement gratuit par défaut si aucun abonnement n'est encore présent
        try:
            # Import local pour éviter tout risque de cycle d'import au chargement du module
            from .views import FREE_SUBSCRIPTION_PRICE_ID

            if not getattr(user, "active_subscription_price_ids", None):
                user.active_subscription_price_ids = [FREE_SUBSCRIPTION_PRICE_ID]
                user.save(update_fields=["active_subscription_price_ids"])
        except Exception:
            # En cas de problème, ne pas bloquer l'inscription Google
            logger.exception("[ADAPTER] Impossible d'attribuer le plan gratuit à l'utilisateur Google")

        # Ajouter le contact à la liste Brevo
        from .services.brevo_service import add_contact_to_list
        add_contact_to_list(user.email, user.first_name, user.last_name)

        return user

    # ------------------------------------------------------------------
    # populate_user : données Google → champs User
    # ------------------------------------------------------------------
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)

        if data.get('email') and not user.email:
            user.email = data['email']

        if not user.username:
            user.username = f"u_{uuid.uuid4().hex[:8]}"

        if not user.first_name:
            fn = data.get('given_name', '') or data.get('first_name', '')
            user.first_name = fn[:150] if fn else ''

        if not user.last_name:
            ln = data.get('family_name', '') or data.get('last_name', '')
            user.last_name = ln[:150] if ln else ''

        return user

    # ------------------------------------------------------------------
    # get_login_redirect_url
    # ------------------------------------------------------------------
    def get_login_redirect_url(self, request):
        return _frontend_redirect()
