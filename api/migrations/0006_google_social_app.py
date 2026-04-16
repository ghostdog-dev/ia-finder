from django.conf import settings
from django.db import migrations
import os


def create_google_social_app(apps, schema_editor):
    """
    Crée ou met à jour la configuration SocialApp pour Google en utilisant
    les variables d'environnement GOOGLE_OAUTH2_CLIENT_ID / SECRET.
    Cela évite de devoir configurer manuellement dans l'admin.
    """
    client_id = os.environ.get('GOOGLE_OAUTH2_CLIENT_ID')
    secret = os.environ.get('GOOGLE_OAUTH2_CLIENT_SECRET')

    if not client_id or not secret:
        # Si les variables ne sont pas définies, on ne fait rien.
        return

    Site = apps.get_model('sites', 'Site')
    SocialApp = apps.get_model('socialaccount', 'SocialApp')

    site_id = getattr(settings, 'SITE_ID', 1)

    site, _ = Site.objects.get_or_create(
        id=site_id,
        defaults={
            'domain': 'localhost',
            'name': 'IAFinder',
        },
    )

    app, _ = SocialApp.objects.update_or_create(
        provider='google',
        name='Google',
        defaults={
            'client_id': client_id,
            'secret': secret,
        },
    )
    app.sites.set([site])


def delete_google_social_app(apps, schema_editor):
    SocialApp = apps.get_model('socialaccount', 'SocialApp')
    SocialApp.objects.filter(provider='google', name='Google').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0005_formation_badge_text_formation_experience_subtitle_and_more'),
        ('sites', '0002_alter_domain_unique'),
        ('socialaccount', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_google_social_app, delete_google_social_app),
    ]

