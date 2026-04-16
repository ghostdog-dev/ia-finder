"""
Custom middlewares: Google token refresh + CSP headers.
"""
import logging
from .google_oauth import is_token_expired, refresh_google_token, get_google_social_account

logger = logging.getLogger(__name__)


class ContentSecurityPolicyMiddleware:
    """
    Adds Content-Security-Policy header to all responses.
    Primarily protects Django Admin pages served by the backend.
    API responses (JSON) are not affected by CSP but having the header is best practice.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if 'Content-Security-Policy' not in response:
            response['Content-Security-Policy'] = (
                "default-src 'self'; "
                "script-src 'self'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https://storage.googleapis.com; "
                "font-src 'self'; "
                "frame-ancestors 'none'; "
                "base-uri 'self'; "
                "object-src 'none'"
            )
        return response


class GoogleTokenRefreshMiddleware:
    """
    Middleware qui vérifie et rafraîchit automatiquement les tokens Google OAuth
    avant chaque requête si l'utilisateur est authentifié et a un compte Google lié.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user and request.user.is_authenticated:
            try:
                social_account = get_google_social_account(request.user)
                if social_account and is_token_expired(social_account):
                    logger.debug(
                        f"Token Google expiré pour l'utilisateur {request.user.id}, "
                        "rafraîchissement automatique..."
                    )
                    refresh_google_token(social_account)
            except Exception as e:
                # Ne pas bloquer la requête en cas d'erreur
                logger.debug(f"GoogleTokenRefreshMiddleware: {e}")

        response = self.get_response(request)
        return response
