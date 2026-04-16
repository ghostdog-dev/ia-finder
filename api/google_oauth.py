"""
Gestion des tokens Google OAuth2 avec refresh automatique
"""
import requests
import logging
from datetime import datetime, timedelta
from django.conf import settings
from allauth.socialaccount.models import SocialAccount, SocialApp

logger = logging.getLogger(__name__)


def get_google_social_account(user):
    """
    Récupère le compte social Google d'un utilisateur

    Args:
        user: L'utilisateur Django

    Returns:
        SocialAccount ou None si l'utilisateur n'a pas de compte Google lié
    """
    try:
        return SocialAccount.objects.get(user=user, provider='google')
    except SocialAccount.DoesNotExist:
        logger.debug(f"Aucun compte Google trouvé pour l'utilisateur {user.id}")
        return None


def is_token_expired(social_account):
    """
    Vérifie si le token d'accès Google est expiré ou va expirer bientôt

    Args:
        social_account: Instance de SocialAccount

    Returns:
        bool: True si le token est expiré ou va expirer dans moins de 5 minutes
    """
    if not social_account or not social_account.extra_data:
        return True

    expires_at = social_account.extra_data.get('expires_at')
    if not expires_at:
        # Pas d'info d'expiration : si on a un access_token, ne pas forcer le refresh
        # (évite des appels inutiles alors que le token fonctionne encore)
        if social_account.extra_data.get('access_token'):
            return False
        return True

    # Convertir expires_at en datetime (c'est un timestamp Unix)
    try:
        expiry_time = datetime.fromtimestamp(expires_at)
        # Considérer expiré si moins de 5 minutes restantes
        buffer_time = timedelta(minutes=5)
        return datetime.now() >= (expiry_time - buffer_time)
    except (ValueError, TypeError) as e:
        logger.error(f"Erreur lors de la vérification d'expiration: {e}")
        return True


def refresh_google_token(social_account):
    """
    Rafraîchit le token d'accès Google en utilisant le refresh token

    Args:
        social_account: Instance de SocialAccount

    Returns:
        dict ou None: Les nouvelles données du token ou None en cas d'erreur
    """
    if not social_account:
        logger.error("Aucun social_account fourni")
        return None

    refresh_token = social_account.extra_data.get('refresh_token')
    if not refresh_token:
        logger.error(f"Aucun refresh_token pour l'utilisateur {social_account.user_id}")
        return None

    # Récupérer les credentials Google depuis SocialApp
    try:
        social_app = SocialApp.objects.get(provider='google')
        client_id = social_app.client_id
        client_secret = social_app.secret
    except SocialApp.DoesNotExist:
        logger.error("SocialApp Google non configuré")
        return None

    # Requête pour rafraîchir le token
    token_url = 'https://oauth2.googleapis.com/token'
    payload = {
        'client_id': client_id,
        'client_secret': client_secret,
        'refresh_token': refresh_token,
        'grant_type': 'refresh_token'
    }

    try:
        response = requests.post(token_url, data=payload, timeout=10)
        response.raise_for_status()

        token_data = response.json()

        # Mettre à jour le SocialAccount avec le nouveau token
        social_account.extra_data['access_token'] = token_data['access_token']

        # Calculer la nouvelle date d'expiration
        expires_in = token_data.get('expires_in', 3600)  # Par défaut 1h
        social_account.extra_data['expires_at'] = int(datetime.now().timestamp()) + expires_in

        # Note: Google ne renvoie pas toujours un nouveau refresh_token
        # On garde l'ancien si pas de nouveau
        if 'refresh_token' in token_data:
            social_account.extra_data['refresh_token'] = token_data['refresh_token']

        social_account.save()

        logger.info(f"Token rafraîchi avec succès pour l'utilisateur {social_account.user_id}")
        return token_data

    except requests.RequestException as e:
        logger.error(f"Erreur lors du refresh du token Google: {e}")
        return None
    except Exception as e:
        logger.error(f"Erreur inattendue lors du refresh du token: {e}")
        return None


def get_valid_google_token(user):
    """
    Récupère un token d'accès Google valide pour un utilisateur
    Rafraîchit automatiquement le token s'il est expiré

    Args:
        user: L'utilisateur Django

    Returns:
        str ou None: Le token d'accès valide ou None en cas d'erreur
    """
    social_account = get_google_social_account(user)

    if not social_account:
        return None

    # Vérifier si le token est expiré
    if is_token_expired(social_account):
        logger.info(f"Token expiré pour l'utilisateur {user.id}, rafraîchissement...")
        token_data = refresh_google_token(social_account)
        if not token_data:
            logger.error(f"Impossible de rafraîchir le token pour l'utilisateur {user.id}")
            return None
        return token_data.get('access_token')

    # Token encore valide
    return social_account.extra_data.get('access_token')


def revoke_google_token(user):
    """
    Révoque le token Google d'un utilisateur (lors de la déconnexion par exemple)

    Args:
        user: L'utilisateur Django

    Returns:
        bool: True si la révocation a réussi, False sinon
    """
    social_account = get_google_social_account(user)

    if not social_account:
        return False

    access_token = social_account.extra_data.get('access_token')
    if not access_token:
        return False

    # Révoquer le token auprès de Google
    revoke_url = 'https://oauth2.googleapis.com/revoke'

    try:
        response = requests.post(
            revoke_url,
            params={'token': access_token},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )

        if response.status_code == 200:
            logger.info(f"Token Google révoqué pour l'utilisateur {user.id}")
            # Nettoyer les données du SocialAccount
            social_account.extra_data = {}
            social_account.save()
            return True
        else:
            logger.warning(f"Échec de la révocation du token Google: {response.status_code}")
            return False

    except requests.RequestException as e:
        logger.error(f"Erreur lors de la révocation du token Google: {e}")
        return False
