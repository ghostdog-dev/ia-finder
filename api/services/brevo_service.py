import logging
from django.conf import settings

logger = logging.getLogger(__name__)


# Envoie un email de réinitialisation de mot de passe via l'API Brevo
def send_reset_code_email(email: str, code: str) -> bool:
    import sib_api_v3_sdk
    from sib_api_v3_sdk.rest import ApiException

    api_key = getattr(settings, 'BREVO_API_KEY', '')
    if not api_key:
        logger.error("BREVO_API_KEY non configurée")
        return False

    sender_name = getattr(settings, 'BREVO_SENDER_NAME', 'IA Finder')
    sender_email = getattr(settings, 'BREVO_SENDER_EMAIL', 'noreply@example.com')

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = api_key
    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; padding: 40px 20px;">
      <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; padding: 40px; box-shadow: 0 4px 24px rgba(0,0,0,0.08);">
        <div style="text-align: center; margin-bottom: 32px;">
          <h1 style="background: linear-gradient(to right, #a855f7, #ec4899); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 28px; margin: 0;">{sender_name}</h1>
        </div>
        <h2 style="color: #1f2937; font-size: 20px; margin-bottom: 16px;">Réinitialisation de mot de passe</h2>
        <p style="color: #6b7280; line-height: 1.6;">Vous avez demandé la réinitialisation de votre mot de passe. Voici votre code de vérification :</p>
        <div style="background: linear-gradient(135deg, #a855f7, #ec4899); border-radius: 12px; padding: 24px; text-align: center; margin: 24px 0;">
          <span style="color: white; font-size: 36px; font-weight: bold; letter-spacing: 8px;">{code}</span>
        </div>
        <p style="color: #6b7280; font-size: 14px;">Ce code expire dans <strong>15 minutes</strong>.</p>
        <p style="color: #9ca3af; font-size: 13px; margin-top: 24px;">Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.</p>
      </div>
    </body>
    </html>
    """

    send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
        to=[sib_api_v3_sdk.SendSmtpEmailTo(email=email)],
        sender=sib_api_v3_sdk.SendSmtpEmailSender(name=sender_name, email=sender_email),
        subject=f"Votre code de réinitialisation - {sender_name}",
        html_content=html_content,
    )

    try:
        api_instance.send_transac_email(send_smtp_email)
        logger.info(f"Email de reset envoyé à {email}")
        return True
    except ApiException as e:
        logger.error(f"Erreur envoi email Brevo: {e}")
        return False


# Ajoute un contact à une liste Brevo (ID configurable via BREVO_CONTACT_LIST_ID)
def add_contact_to_list(email: str, first_name: str = '', last_name: str = '') -> bool:
    import sib_api_v3_sdk
    from sib_api_v3_sdk.rest import ApiException

    api_key = getattr(settings, 'BREVO_API_KEY', '')
    if not api_key:
        logger.error("BREVO_API_KEY non configurée")
        return False

    list_id = int(getattr(settings, 'BREVO_CONTACT_LIST_ID', 0) or 0)
    if not list_id:
        logger.warning("BREVO_CONTACT_LIST_ID non configurée, contact non ajouté")
        return False

    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = api_key
    api_instance = sib_api_v3_sdk.ContactsApi(sib_api_v3_sdk.ApiClient(configuration))

    contact = sib_api_v3_sdk.CreateContact(
        email=email,
        list_ids=[list_id],
        attributes={'PRENOM': first_name, 'NOM': last_name},
        update_enabled=True,
    )

    try:
        api_instance.create_contact(contact)
        logger.info(f"Contact Brevo ajouté: {email}")
        return True
    except ApiException as e:
        logger.error(f"Erreur ajout contact Brevo: {e}")
        return False
