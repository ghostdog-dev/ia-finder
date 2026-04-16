"""
Data migration : remplit tous les champs dynamiques (JSON, relations)
de la page d'accueil avec des valeurs par défaut issues du HTML de référence.
Les champs CharField/TextField utilisent leurs defaults = inutile de les re-poser.
"""
from django.db import migrations


HERO_BULLETS = [
    "Découvrir les meilleurs outils IA en français (texte, image, audio, business…).",
    "Apprendre à s'en servir pas à pas avec une formation guidée en 30 jours.",
    "Garder une vue d'ensemble grâce à IA Finder pour ne pas se perdre dans la jungle des outils.",
]

HERO_STATS = [
    "200+ outils IA référencés",
    "150 000+ inscrits & lecteurs",
    "30 jours pour maîtriser l'IA",
]

FORMATION_FEATURES = [
    "30 modules progressifs, pensés pour les pros (freelances, salariés, dirigeants, créateurs).",
    "Des modèles de prompts prêts à l'emploi pour ChatGPT, Gemini, Grok, Claude & co.",
    "Focus usages concrets : TikTok, YouTube, email, blog, Amazon, tunnel de vente, service client…",
    "IA Finder complet inclus pour retrouver et organiser les outils qui vous font gagner du temps.",
]

FORMATION_MINI_PREVIEW = [
    {"k": "Compétence validée", "v": "Prompt \u201Cparfait\u201D"},
    {"k": "Livrable", "v": "Script vidéo"},
    {"k": "Résultat", "v": "Tunnel simple"},
]

HOW_IT_WORKS_STEPS = [
    {
        "title": "Choisissez le bon outil",
        "description": "IA Finder vous aide à comparer les outils par usage (texte, image, audio, productivité, business) et à éviter la « jungle » des outils.",
        "number_label": "\u2460",
        "order": 1,
    },
    {
        "title": "Appliquez la méthode 30 jours",
        "description": "Un module court par jour. Prompts, checklists et modèles prêts à l'emploi pour des résultats visibles, sans jargon.",
        "number_label": "\u2461",
        "order": 2,
    },
    {
        "title": "Obtenez des résultats mesurables",
        "description": "Plus de productivité, plus de contenu, des leads, des ventes — et une organisation plus solide grâce à l'IA.",
        "number_label": "\u2462",
        "order": 3,
    },
]

TESTIMONIALS = [
    {
        "name": "Sarah",
        "role": "Freelance · contenus",
        "quote": "Je pensais déjà 'connaître' ChatGPT… en fait je faisais n'importe quoi. Là, j'ai une méthode et des prompts qui collent à mon business.",
        "stars": 5,
        "order": 1,
    },
    {
        "name": "Mehdi",
        "role": "Indépendant · services",
        "quote": "C'est le déclic. J'ai structuré mon offre, créé un lead magnet, et j'ai enfin des demandes qualifiées.",
        "stars": 5,
        "order": 2,
    },
    {
        "name": "Julie",
        "role": "Créatrice",
        "quote": "C'est concret. Chaque jour je fais 20–30 min et j'applique. Résultat : j'écris plus vite + je publie plus régulièrement.",
        "stars": 5,
        "order": 3,
    },
    {
        "name": "Thomas",
        "role": "Salarié · marketing",
        "quote": "J'ai aimé que ça marche avec Gemini et Claude aussi. Pas besoin d'être 'tech', c'est juste bien expliqué.",
        "stars": 4,
        "order": 4,
    },
    {
        "name": "Karim",
        "role": "Consultant",
        "quote": "La partie ventes/closing est sous-cotée. J'ai repris mes arguments, mes objections, et mes pages — conversion en hausse.",
        "stars": 5,
        "order": 5,
    },
    {
        "name": "Romain",
        "role": "Entrepreneur",
        "quote": "Les modèles + checklists font gagner un temps énorme. Et l'IA Finder m'aide à garder une 'bibliothèque' propre.",
        "stars": 5,
        "order": 6,
    },
]

GUIDE_CARDS = [
    {
        "category": "Prompting",
        "title": "10 prompts qui font vraiment la différence",
        "description": "Modèles directs, réutilisables, pour écrire, structurer, vendre et avancer sur vos tâches.",
        "read_time": "6 min",
        "cover_variant": "lines",
        "cover_kpis": [],
        "cta_label": "Lire",
        "cta_kind": "link",
        "cta_url": "/blog",
        "order": 1,
    },
    {
        "category": "Business",
        "title": "Générer des leads qualifiés avec l'IA",
        "description": "Un tunnel simple et des prompts orientés lead magnet + relance pour prospecter sans y passer des heures.",
        "read_time": "8 min",
        "cover_variant": "kpi",
        "cover_kpis": [
            {"b": "+", "span": "Leads"},
            {"b": "\u2713", "span": "Tunnel"},
            {"b": "\u2197", "span": "Ventes"},
        ],
        "cta_label": "Lire",
        "cta_kind": "link",
        "cta_url": "/blog",
        "order": 2,
    },
    {
        "category": "Productivité",
        "title": "L'IA comme copilote quotidien",
        "description": "Organisation, email, todo-list, synthèse : intégrer l'IA dans votre routine sans déranger vos outils habituels.",
        "read_time": "5 min",
        "cover_variant": "task",
        "cover_kpis": [],
        "cta_label": "Lire",
        "cta_kind": "link",
        "cta_url": "/blog",
        "order": 3,
    },
]

SPONSORS = [
    # Pas d'images : on sème juste les noms (les logos peuvent être uploadés ensuite depuis l'admin)
    {"name": "Notion", "order": 1},
    {"name": "SNCF", "order": 2},
    {"name": "La Poste", "order": 3},
    {"name": "AdCreative.ai", "order": 4},
    {"name": "Sorbonne Université", "order": 5},
]


def seed_home(apps, schema_editor):
    HomePageContent = apps.get_model("cms", "HomePageContent")
    HomeHowItWorksStep = apps.get_model("cms", "HomeHowItWorksStep")
    HomeTestimonial = apps.get_model("cms", "HomeTestimonial")
    HomeGuideCard = apps.get_model("cms", "HomeGuideCard")
    HomeSponsor = apps.get_model("cms", "HomeSponsor")

    # Singleton : créer / récupérer
    page, _ = HomePageContent.objects.get_or_create(pk=1)

    # Remplir les JSONField s'ils sont vides
    if not page.hero_bullets:
        page.hero_bullets = HERO_BULLETS
    if not page.hero_stats:
        page.hero_stats = HERO_STATS
    if not page.formation_preview_features:
        page.formation_preview_features = FORMATION_FEATURES
    if not page.formation_preview_mini_preview:
        page.formation_preview_mini_preview = FORMATION_MINI_PREVIEW
    page.save()

    # How it works steps (si aucune existante)
    if not HomeHowItWorksStep.objects.exists():
        for step in HOW_IT_WORKS_STEPS:
            HomeHowItWorksStep.objects.create(is_active=True, **step)

    # Testimonials (si aucune existante)
    if not HomeTestimonial.objects.exists():
        for t in TESTIMONIALS:
            HomeTestimonial.objects.create(is_active=True, **t)

    # Guide cards (si aucune existante)
    if not HomeGuideCard.objects.exists():
        for g in GUIDE_CARDS:
            HomeGuideCard.objects.create(is_active=True, **g)

    # Sponsors
    if not HomeSponsor.objects.exists():
        for s in SPONSORS:
            HomeSponsor.objects.create(is_active=True, **s)


def unseed_home(apps, schema_editor):
    # Les données sont conservées lors d'un rollback pour ne pas perdre d'éditions.
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0004_homesponsor_alter_hometrustlogo_options_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_home, reverse_code=unseed_home),
    ]
