"""
Signaux côté api pour garantir la cohérence des données utilisateur
après suppression d'objets référencés dans des JSONField (ex. AIFinderTool
référencé par User.ai_favorites).
"""
from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import AIFinderTool, User


@receiver(post_delete, sender=AIFinderTool)
def cleanup_ai_favorites_on_tool_delete(sender, instance, **kwargs):
    """
    Quand un outil est supprimé, retire son id du `ai_favorites` JSONField de
    tous les utilisateurs qui l'avaient en favori. Évite les ids orphelins
    qui font diverger DB et affichage frontend.
    """
    tool_id = instance.id
    users_with_fav = User.objects.filter(ai_favorites__contains=tool_id)
    with transaction.atomic():
        for user in users_with_fav:
            favs = user.ai_favorites or []
            cleaned = [fid for fid in favs if fid != tool_id]
            if len(cleaned) != len(favs):
                user.ai_favorites = cleaned
                user.save(update_fields=["ai_favorites"])
