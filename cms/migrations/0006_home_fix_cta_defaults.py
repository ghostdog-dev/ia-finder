"""
Corrige les CTAs du singleton HomePageContent pour utiliser les valeurs
alignées sur le HTML de référence (et non les defaults d'anciennes migrations).
Cette migration écrase UNIQUEMENT les 4 colonnes par CTA.
Les tests/textes éditoriaux ne sont pas touchés.
"""
from django.db import migrations


# (prefix, label, kind, url, stripe_price_id)
HOME_CTAS = [
    ("hero_cta_primary", "Rejoindre la formation IA 30 jours – 49,90 €", "stripe", "/formation", ""),
    ("hero_cta_secondary", "Explorer les outils IA (gratuit)", "link", "/ia-finder", ""),

    ("how_it_works_cta_primary", "Voir la formation – 49,90 €", "stripe", "/formation", ""),
    ("how_it_works_cta_secondary", "Explorer l'IA Finder", "link", "/ia-finder", ""),

    ("formation_preview_header_cta_primary", "Accéder à la formation – 49,90 €", "stripe", "/formation", ""),
    ("formation_preview_header_cta_secondary", "Voir le programme complet", "anchor", "/formation#programme", ""),

    ("formation_preview_main_cta", "Rejoindre la formation maintenant", "stripe", "/formation", ""),
    ("formation_preview_guide_cta", "Lire un guide avant de se lancer", "link", "/blog", ""),

    ("formation_preview_offer_cta", "Accéder immédiatement à la formation", "stripe", "/formation", ""),

    ("ia_finder_preview_header_cta_primary", "Accéder à IA Finder (gratuit)", "link", "/ia-finder", ""),
    ("ia_finder_preview_header_cta_secondary", "Voir la formation", "link", "/formation", ""),

    ("alternatives_preview_header_cta_primary", "Voir toutes les alternatives", "link", "/alternatives", ""),
    ("alternatives_preview_header_cta_secondary", "Explorer l'IA Finder", "link", "/ia-finder", ""),

    ("guides_header_cta_primary", "Voir tous les guides", "link", "/blog", ""),
    ("guides_header_cta_secondary", "Voir la formation", "link", "/formation", ""),

    ("testimonials_cta_primary", "Rejoindre la formation – 49,90 €", "stripe", "/formation", ""),
    ("testimonials_cta_secondary", "Voir le programme", "anchor", "/formation#programme", ""),

    ("partners_header_cta_primary", "Voir les offres", "link", "/partenaires", ""),
    ("partners_header_cta_secondary", "Proposer un partenariat", "link", "/partenaires", ""),

    ("final_cta_primary", "Rejoindre la formation IA 30 jours – 49,90 €", "stripe", "/formation", ""),
    ("final_cta_secondary", "Explorer les outils IA (gratuit)", "anchor", "#ia-finder", ""),
]


def fix_ctas(apps, schema_editor):
    HomePageContent = apps.get_model("cms", "HomePageContent")
    page, _ = HomePageContent.objects.get_or_create(pk=1)
    updated_fields = []
    for prefix, label, kind, url, stripe_id in HOME_CTAS:
        setattr(page, f"{prefix}_label", label)
        setattr(page, f"{prefix}_kind", kind)
        setattr(page, f"{prefix}_url", url)
        setattr(page, f"{prefix}_stripe_price_id", stripe_id)
        updated_fields.extend([
            f"{prefix}_label", f"{prefix}_kind", f"{prefix}_url", f"{prefix}_stripe_price_id",
        ])
    page.save(update_fields=updated_fields)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [("cms", "0005_home_seed_defaults")]
    operations = [migrations.RunPython(fix_ctas, reverse_code=noop)]
