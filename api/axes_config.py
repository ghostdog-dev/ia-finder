"""
Configuration client identification via device fingerprint.
Utilisé par django-axes (brute force) et DRF throttling (rate limiting).

Le frontend envoie un header X-Device-Fingerprint généré par FingerprintJS (open-source, MIT).
"""
import logging
from rest_framework.throttling import AnonRateThrottle

logger = logging.getLogger(__name__)


def get_client_identifier(request):
    """
    Retourne le device fingerprint depuis le header HTTP.
    Fallback sur le User-Agent si pas de fingerprint (bots, API tools, curl).
    """
    fingerprint = request.META.get('HTTP_X_DEVICE_FINGERPRINT', '')
    if fingerprint:
        return fingerprint

    # Fallback: User-Agent (mieux que l'IP pour identifier un client sans fingerprint)
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    if user_agent:
        return f'ua_{hash(user_agent) & 0xFFFFFFFF:08x}'

    # Dernier recours: IP (ne devrait pas arriver en pratique)
    return request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', 'unknown'))


class FingerprintThrottle(AnonRateThrottle):
    """
    Throttle basé sur le device fingerprint au lieu de l'IP.
    Hérite de AnonRateThrottle mais override get_ident() pour utiliser le fingerprint.
    Utilisé uniquement pour password_reset_request (rate en dur).
    """
    rate = '3/hour'

    def get_ident(self, request):
        return get_client_identifier(request)


class ApiFingerprintThrottle(AnonRateThrottle):
    """
    Throttle global API basé sur le device fingerprint au lieu de l'IP.
    Utilise scope='anon' pour que le rate vienne de DEFAULT_THROTTLE_RATES['anon'].
    """
    scope = 'anon'

    def get_ident(self, request):
        return get_client_identifier(request)
