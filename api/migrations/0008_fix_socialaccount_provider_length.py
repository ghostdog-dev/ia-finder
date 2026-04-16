# Generated manually to fix provider field length in socialaccount_socialaccount

from django.db import migrations


def fix_socialaccount_provider_length(apps, schema_editor):
    """
    Augmente la taille du champ provider dans socialaccount_socialaccount de 50 à 200 caractères.
    Cela permet de stocker des client IDs longs si nécessaire.
    """
    db_vendor = schema_editor.connection.vendor
    if db_vendor == 'postgresql':
        # Augmenter la taille du champ provider de 50 à 200 caractères
        schema_editor.execute(
            "ALTER TABLE socialaccount_socialaccount ALTER COLUMN provider TYPE varchar(200);"
        )
    # SQLite: ignoré car utilisé uniquement en local


def reverse_fix_socialaccount_provider_length(apps, schema_editor):
    """Revert: remet la taille à 50 caractères"""
    db_vendor = schema_editor.connection.vendor
    if db_vendor == 'postgresql':
        schema_editor.execute(
            "ALTER TABLE socialaccount_socialaccount ALTER COLUMN provider TYPE varchar(50);"
        )


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0007_fix_socialapp_provider_30_chars'),
        ('socialaccount', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(
            fix_socialaccount_provider_length,
            reverse_fix_socialaccount_provider_length,
        ),
    ]
