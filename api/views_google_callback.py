import re
import logging
from django.db import IntegrityError
from django.contrib.auth import login
from django.http import HttpResponseRedirect
from django.conf import settings
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.models import SocialAccount

logger = logging.getLogger(__name__)


# Récupère l'URL du frontend (configurée via FRONTEND_URL dans les settings)
def _get_frontend_url():
    return getattr(settings, 'FRONTEND_URL', '') or '/'


def google_callback_wrapper(request):
    """
    Wrapper autour du callback AllAuth Google.
    1. Tente le callback AllAuth normal
    2. Si ImmediateHttpResponse → retourne la réponse (login via adapter)
    3. Si IntegrityError (SocialAccount dupliqué) → login via le compte existant
    """
    logger.info("[GOOGLE_CB] Callback Google appelé")

    try:
        from allauth.socialaccount.providers.google.views import oauth2_callback
        return oauth2_callback(request)

    except ImmediateHttpResponse as e:
        # AllAuth/adapter a déclenché une redirection immédiate (ex: _login_and_redirect)
        # Retourner la réponse contenue (qui inclut le Set-Cookie de session)
        logger.info("[GOOGLE_CB] ImmediateHttpResponse interceptée, redirection")
        return e.response

    except IntegrityError as e:
        error_msg = str(e)
        logger.warning(f"[GOOGLE_CB] IntegrityError interceptée: {error_msg}")

        # Extraire le uid depuis le message d'erreur PostgreSQL
        # Format: Key (provider, uid)=(google, 123456789) already exists.
        match = re.search(r'uid\)=\((\w+),\s*(\d+)\)', error_msg)
        if not match:
            logger.error("[GOOGLE_CB] Impossible d'extraire uid du message d'erreur")
            return HttpResponseRedirect(f"{_get_frontend_url()}?auth=error")

        uid = match.group(2)
        logger.info(f"[GOOGLE_CB] uid extrait: {uid}")

        # Retrouver le SocialAccount existant
        sa = SocialAccount.objects.filter(uid=uid).first()
        if not sa:
            logger.error(f"[GOOGLE_CB] SocialAccount uid={uid} introuvable")
            return HttpResponseRedirect(f"{_get_frontend_url()}?auth=error")

        # Login et redirect
        user = sa.user
        logger.info(f"[GOOGLE_CB] Login user id={user.id} email={user.email}")
        login(request, user, backend='allauth.account.auth_backends.AuthenticationBackend')
        return HttpResponseRedirect(f"{_get_frontend_url()}?auth=success")

    except Exception as e:
        logger.error(f"[GOOGLE_CB] Erreur inattendue: {type(e).__name__}: {e}", exc_info=True)
        return HttpResponseRedirect(f"{_get_frontend_url()}?auth=error")
