# Migration de seed du CMS : remplit les contenus par défaut.
# Les logos sponsors sont copiés depuis un dossier frontend optionnel
# (configurable via FRONTEND_PUBLIC_DIR) vers MEDIA_ROOT/cms/sponsors/.
# Si le dossier n'existe pas, les logos sont simplement skippés.
import os
import shutil
from pathlib import Path
from django.db import migrations
from django.conf import settings


# Dossier frontend optionnel pour la copie des logos sponsors
_frontend_env = os.environ.get('FRONTEND_PUBLIC_DIR', '')
FRONTEND_PUBLIC = Path(_frontend_env) if _frontend_env else Path(settings.BASE_DIR).parent / "frontend" / "public"

SPONSORS = [
    {
        "name": "Notion",
        "src_light": "img/vrAc7bbLxdPxN1lbYItt0d5btw.avif",
        "src_dark": "img/vrAc7bbLxdPxN1lbYItt0d5btw - Modifié.png",
    },
    {"name": "SNCF", "src_light": "img/sncf.avif", "src_dark": None},
    {"name": "La Poste", "src_light": "img/La_Poste_(Frankreich)_logo.svg.avif", "src_dark": None},
    {"name": "AdCreative.ai", "src_light": "img/adcreative-ai-logo.avif", "src_dark": None},
    {"name": "Sorbonne Université", "src_light": "img/Logo_of_Sorbonne_University.svg.avif", "src_dark": None},
]


# 8 blocs CTA `kind=stripe` sur HomePageContent → tous utilisent le price ID
# de la formation principale (id=2, active).
STRIPE_CTA_PREFIXES = [
    "hero_cta_primary",
    "how_it_works_cta_primary",
    "formation_preview_header_cta_primary",
    "formation_preview_main_cta",
    "formation_preview_offer_cta",
    "testimonials_cta_primary",
    "final_cta_primary",
]


# Pills décoratives pour Alternatives preview (correspondance avec ui_kind).
PILL_BY_UI = {
    "lines": "Résumés propres",
    "kpi": "Réponses sourcées",
    "grid": "Rapide & précis",
    "img": "Style premium",
    "doc": "Docs & mails",
    "code": "Prototypes",
}
UI_ROTATION = ["lines", "kpi", "grid", "img", "doc", "code"]

# Mapping slug → pack personnalisé (si on reconnaît un outil "connu")
KNOWN_TOOLS = {
    "claude": {
        "subtitle": "Anthropic",
        "ideal_for": "équipes, rédactions",
        "ui_kind": "lines",
        "pill_label": "Résumés propres",
    },
    "perplexity": {
        "subtitle": "Search",
        "ideal_for": "veille, SEO",
        "ui_kind": "kpi",
        "pill_label": "Réponses sourcées",
        "ui_kpi_labels": [
            {"b": "+", "span": "Sources"},
            {"b": "\u2713", "span": "Liens"},
            {"b": "\u2197", "span": "Veille"},
        ],
    },
    "mistral": {
        "subtitle": "Europe",
        "ideal_for": "business, équipes",
        "ui_kind": "grid",
        "pill_label": "Rapide & précis",
    },
    "midjourney": {
        "subtitle": "Image",
        "ideal_for": "créateurs, agences",
        "ui_kind": "img",
        "pill_label": "Style premium",
    },
    "copilot": {
        "subtitle": "Microsoft",
        "ideal_for": "entreprises",
        "ui_kind": "doc",
        "pill_label": "Docs & mails",
    },
    "replit": {
        "subtitle": "Code",
        "ideal_for": "produits, MVP",
        "ui_kind": "code",
        "pill_label": "Prototypes",
    },
}


def copy_logo(src_relative, dest_dir_relative):
    """Copie un fichier depuis public/img/ vers MEDIA_ROOT/dest_dir/ et renvoie
    le chemin relatif à MEDIA_ROOT (stocké dans l'ImageField)."""
    if not src_relative:
        return ""
    src = FRONTEND_PUBLIC / src_relative
    if not src.exists():
        return ""
    dest_dir = Path(settings.MEDIA_ROOT) / dest_dir_relative
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if not dest.exists():
        shutil.copy2(src, dest)
    return str(Path(dest_dir_relative) / src.name)


def populate(apps, schema_editor):
    HomePageContent = apps.get_model("cms", "HomePageContent")
    HomeSponsor = apps.get_model("cms", "HomeSponsor")
    AIFinderTool = apps.get_model("api", "AIFinderTool")
    Partenaire = apps.get_model("api", "Partenaire")
    Formation = apps.get_model("api", "Formation")

    # --- 1. Copier les logos sponsors ---
    existing_sponsors = {s.name: s for s in HomeSponsor.objects.all()}
    for cfg in SPONSORS:
        name = cfg["name"]
        sponsor = existing_sponsors.get(name) or HomeSponsor.objects.create(
            name=name, order=SPONSORS.index(cfg) + 1, is_active=True,
        )
        light_rel = copy_logo(cfg["src_light"], "cms/sponsors/light")
        if light_rel and not sponsor.logo_light:
            sponsor.logo_light.name = light_rel
        dark_rel = copy_logo(cfg.get("src_dark"), "cms/sponsors/dark")
        if dark_rel and not sponsor.logo_dark:
            sponsor.logo_dark.name = dark_rel
        sponsor.save()

    # --- 2. Stripe price ID sur CTAs ---
    active_formation = (
        Formation.objects.filter(is_active=True)
        .exclude(stripe_price_id__isnull=True).exclude(stripe_price_id="")
        .order_by("id").first()
    )
    price_id = active_formation.stripe_price_id if active_formation else ""

    page, _ = HomePageContent.objects.get_or_create(pk=1)
    if price_id:
        for prefix in STRIPE_CTA_PREFIXES:
            setattr(page, f"{prefix}_stripe_price_id", price_id)
    page.save()

    # --- 3. Sélection d'outils ---
    all_tools = list(
        AIFinderTool.objects.filter(is_published=True).order_by("-favorites_count", "name")
    )

    def pick_tools(exclude_slugs=None, limit=8):
        exclude_slugs = set(exclude_slugs or [])
        picked = []
        # Priorité aux slugs connus quand pertinent, sinon premiers populaires
        for t in all_tools:
            if t.slug in exclude_slugs:
                continue
            picked.append(t)
            if len(picked) >= limit:
                break
        return picked

    # Hero spotlight : 8 outils connus si possible
    priority_slugs = ["chatgpt", "gemini", "claude", "grok", "mistral", "perplexity", "midjourney", "copilot"]
    hero_spotlight = []
    by_slug = {t.slug: t for t in all_tools}
    for s in priority_slugs:
        if s in by_slug:
            hero_spotlight.append(by_slug[s])
    # Complète jusqu'à 8
    for t in all_tools:
        if len(hero_spotlight) >= 8:
            break
        if t not in hero_spotlight:
            hero_spotlight.append(t)
    if not page.hero_spotlight_tools.exists():
        page.hero_spotlight_tools.set(hero_spotlight[:8])

    # IA Finder preview : 3 outils (premiers du catalogue non déjà dans hero)
    hero_ids = {t.id for t in hero_spotlight}
    finder_preview = [t for t in all_tools if t.id not in hero_ids][:3]
    if not page.ia_finder_preview_tools.exists():
        page.ia_finder_preview_tools.set(finder_preview)

    # Alternatives preview : 6 outils
    alt_slugs = ["claude", "perplexity", "mistral", "midjourney", "copilot", "replit"]
    alt_preview = [by_slug[s] for s in alt_slugs if s in by_slug]
    for t in all_tools:
        if len(alt_preview) >= 6:
            break
        if t not in alt_preview:
            alt_preview.append(t)
    if not page.alternatives_preview_tools.exists():
        page.alternatives_preview_tools.set(alt_preview[:6])

    # Partners preview : tous les partenaires actifs (max 3)
    all_partners = list(Partenaire.objects.filter(is_active=True).order_by("title")[:3])
    if not page.partners_preview_partners.exists():
        page.partners_preview_partners.set(all_partners)

    # --- 4. Remplir AIFinderTool : pill_label / ui_kind / subtitle / ideal_for ---
    # Pour les outils connus (claude, perplexity, ...), appliquer leur pack personnalisé
    for slug, fields in KNOWN_TOOLS.items():
        t = by_slug.get(slug)
        if not t:
            continue
        updated = []
        for k, v in fields.items():
            if not getattr(t, k, None):  # ne remplace pas si déjà rempli manuellement
                setattr(t, k, v)
                updated.append(k)
        if updated:
            t.save(update_fields=updated)

    # Pour les autres outils de alt_preview (au cas où les 6 ne sont pas tous connus),
    # assigner ui_kind/pill_label par index de rotation pour éviter des cartes vides
    for i, t in enumerate(alt_preview[:6]):
        if not t.ui_kind:
            t.ui_kind = UI_ROTATION[i % len(UI_ROTATION)]
        if not t.pill_label:
            t.pill_label = PILL_BY_UI.get(t.ui_kind, "")
        if not t.subtitle and t.main_categories.exists():
            t.subtitle = t.main_categories.first().name
        t.save(update_fields=["ui_kind", "pill_label", "subtitle"])

    # --- 5. Partenaires : badge/note/CTA defaults ---
    for p in Partenaire.objects.all():
        changed = []
        if not p.badge_label:
            p.badge_label = p.discount_label or "Offre recommandée"
            changed.append("badge_label")
        if not p.note:
            p.note = "Offre partenaire susceptible d'évoluer. Détails complets sur la fiche IA Finder dédiée."
            changed.append("note")
        if not p.cta_label:
            p.cta_label = "Profiter de l'offre"
            changed.append("cta_label")
        if not p.cta_kind:
            p.cta_kind = "external"
            changed.append("cta_kind")
        if not p.cta_url:
            p.cta_url = p.affiliation_url or ""
            changed.append("cta_url")
        if changed:
            p.save(update_fields=changed)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0006_home_fix_cta_defaults"),
        ("api", "0014_aifindertool_ideal_for_aifindertool_pill_label_and_more"),
    ]
    operations = [migrations.RunPython(populate, reverse_code=noop)]
