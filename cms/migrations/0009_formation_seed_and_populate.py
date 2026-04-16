"""
Seed data pour la page formation :
- singleton : remplit hero_dashboard_skills (JSONField) + Stripe price IDs sur tous
  les CTAs `kind=stripe`.
- modèles liés : FormationTargetAudience, FormationTimelinePhase,
  FormationTestimonial, FormationFAQ, FormationWhatYouGetCard si vides.
"""
from django.db import migrations


HERO_DASHBOARD_SKILLS = [
    {"label": "Prompts « parfaits »", "done": True},
    {"label": "Contenu multicanal", "done": True},
    {"label": "Leads & tunnels", "done": True},
    {"label": "Closing & objections", "done": False},
    {"label": "Automatisations", "done": False},
    {"label": "Suivi & finances", "done": False},
]

HERO_USER_STATS = [
    "+200 000 visiteurs/mois",
    "Paiement unique",
    "Mises à jour incluses",
    "Accès à vie",
]

HERO_FEATURES_LABELS = [
    "Paiement unique",
    "Accès à vie",
    "Mises à jour incluses",
    "ChatGPT / Gemini / Grok",
]

HERO_BULLETS = [
    "30 modules actionnables + modèles prêts à l'emploi (prompts, scripts, checklists).",
    "5 blocs leads → ventes → automatisation.",
    "Compatible multi-IA : vous appliquez la méthode sur ChatGPT, Gemini, Grok, Claude & co.",
]

WHAT_YOU_GET_GAINS = [
    "Une méthode structurée en 5 blocs + 30 jours.",
    "Une bibliothèque de modèles et prompts utilisables.",
    "Une compétence IA valorisable (clients, carrière, business).",
]
WHAT_YOU_GET_AVOIDS = [
    "Scroller des heures sans jamais appliquer.",
    "Copier des prompts « au hasard » qui ne collent pas à ton contexte.",
    "Remettre l'IA à plus tard alors que le marché avance.",
]

TARGET_AUDIENCES = [
    {
        "icon_name": "Briefcase",
        "title": "Freelances & indépendants",
        "description": "Facturer plus, livrer plus vite, produire du contenu en continu, automatiser prospection & suivi client.",
        "order": 1,
    },
    {
        "icon_name": "Building2",
        "title": "Entrepreneurs & dirigeants",
        "description": "Clarifier l'offre, structurer un tunnel, analyser chiffres, documenter process et déléguer à l'IA.",
        "order": 2,
    },
    {
        "icon_name": "Users",
        "title": "Salariés & créateurs",
        "description": "Gagner du temps sur mails, rapports, scripts, posts, vidéos… et prendre une longueur d'avance.",
        "order": 3,
    },
]

TIMELINE_PHASES = [
    {
        "days": "J1-J6",
        "color": "indigo",
        "dot_color": "indigo",
        "title": "Fondations IA : prompts « parfaits » et méthode",
        "description": "Tu apprends à écrire des prompts précis, contextualisés et réutilisables. Plus de réponses « moyennes ».",
        "badges": [
            {"label": "Prompt framework", "detail": "Rôle · Objectif · Contrainte"},
            {"label": "Bibliothèque", "detail": "20+ prompts business"},
        ],
        "bullets": [
            "Structurer un prompt utilisable en pro",
            "Distinguer ce que l'IA sait faire vs ce qu'elle ne sait pas",
            "Se créer une bibliothèque personnelle",
        ],
        "link_label": "Prompt maîtrisé",
        "order": 1,
    },
    {
        "days": "J7-J12",
        "color": "cyan",
        "dot_color": "cyan",
        "title": "Contenu multicanal : écrire, structurer, publier",
        "description": "Produis du contenu texte, scripts, emails et pages avec une méthode cohérente, sans te disperser.",
        "badges": [
            {"label": "Blog + LinkedIn", "detail": "Templates prêts"},
            {"label": "Script vidéo", "detail": "TikTok / YouTube"},
        ],
        "bullets": [
            "Un système pour écrire 3× plus vite",
            "Un modèle de landing page convertible",
            "Adapter un même message par canal",
        ],
        "link_label": "Contenu multicanal",
        "order": 2,
    },
    {
        "days": "J13-J18",
        "color": "green",
        "dot_color": "green",
        "title": "Leads & tunnels : générer des contacts qualifiés",
        "description": "Construis un tunnel simple (lead magnet → email → offre) et industrialise la prospection.",
        "badges": [
            {"label": "Lead magnet", "detail": "Contenu offert"},
            {"label": "Séquence email", "detail": "5 emails types"},
        ],
        "bullets": [
            "Identifier une promesse claire",
            "Rédiger une séquence d'emails qui fonctionne",
            "Automatiser relances & suivi simple",
        ],
        "link_label": "Tunnel simple opérationnel",
        "order": 3,
    },
    {
        "days": "J19-J24",
        "color": "orange",
        "dot_color": "orange",
        "title": "Closing & objections : convertir avec clarté",
        "description": "Comment structurer un discours de vente, traiter les objections avec l'IA et closer sereinement.",
        "badges": [
            {"label": "Argumentaire", "detail": "Schéma PAS"},
            {"label": "Objections", "detail": "10 types communs"},
        ],
        "bullets": [
            "Préparer une offre difficile à refuser",
            "Traiter les objections sans y passer 2h",
            "Closer par email / visio / message",
        ],
        "link_label": "Conversion en hausse",
        "order": 4,
    },
    {
        "days": "J25-J30",
        "color": "violet",
        "dot_color": "violet",
        "title": "Automatisation & organisation : scaler sans te cramer",
        "description": "Automatise les tâches répétitives, organise ta semaine et continue d'appliquer après la formation.",
        "badges": [
            {"label": "Workflow", "detail": "No-code simple"},
            {"label": "Plan 90 jours", "detail": "Routine et rituels"},
        ],
        "bullets": [
            "Automatiser une tâche manuelle clé",
            "Organiser sa semaine autour de l'IA",
            "Plan de continuité sur 90 jours",
        ],
        "link_label": "Système autonome",
        "order": 5,
    },
]

TESTIMONIALS = [
    {
        "name": "Alex",
        "role": "Freelance · SEO",
        "quote": "Avant la formation, je perdais un temps fou à peaufiner mes prompts. Là, j'ai un système qui tourne — je livre plus vite et mieux.",
        "stars": 5,
        "order": 1,
    },
    {
        "name": "Sophie",
        "role": "E-commerce",
        "quote": "Les modèles de tunnel + les prompts produit m'ont fait gagner 3 semaines de boulot. Résultat concret dès le premier mois.",
        "stars": 5,
        "order": 2,
    },
    {
        "name": "Mehdi",
        "role": "Consultant",
        "quote": "Le bloc leads m'a débloqué. Je sors plus de contenu, plus régulièrement, et je signe plus facilement.",
        "stars": 5,
        "order": 3,
    },
    {
        "name": "Julie",
        "role": "Créatrice",
        "quote": "C'est le format le plus actionable que j'ai suivi sur l'IA. 20 min/jour et j'applique tout de suite.",
        "stars": 5,
        "order": 4,
    },
    {
        "name": "Romain",
        "role": "Entrepreneur",
        "quote": "J'avais déjà testé ChatGPT pendant 6 mois avant. La formation m'a permis de structurer, enfin.",
        "stars": 5,
        "order": 5,
    },
    {
        "name": "Léa",
        "role": "Salariée · marketing",
        "quote": "Même en entreprise, je gagne 5-6h par semaine. Mes notes de synthèse et mes rapports sont beaucoup plus clairs.",
        "stars": 4,
        "order": 6,
    },
]

FAQS = [
    {
        "question": "Je suis débutant(e) avec l'IA, c'est pour moi ?",
        "answer": "Oui. Ça part de zéro, sans code, avec des exemples et des prompts prêts à l'emploi.",
        "order": 1,
    },
    {
        "question": "Combien de temps par jour ?",
        "answer": "20 à 30 minutes pour regarder + appliquer. Tu peux aussi regrouper plusieurs jours.",
        "order": 2,
    },
    {
        "question": "Je dois payer ChatGPT Plus ou Gemini Pro ?",
        "answer": "Non. Tu peux appliquer avec des versions gratuites/freemium. Les options payantes sont un bonus.",
        "order": 3,
    },
    {
        "question": "Il y a un abonnement ?",
        "answer": "Non. Paiement unique. Accès à vie. Pas de renouvellement automatique.",
        "order": 4,
    },
    {
        "question": "Et si je n'ai pas encore d'idée business ?",
        "answer": "La formation t'aide à clarifier usages et objectifs. Même salarié(e), tu gagnes en efficacité.",
        "order": 5,
    },
]

WHAT_YOU_GET_CARDS = [
    {
        "number": "1",
        "title": "30 modules courts & actionnables",
        "description": "Objectif précis + exemples + prompts à copier-coller. Tu peux suivre jour par jour ou à ton rythme.",
        "order": 1,
    },
    {
        "number": "2",
        "title": "Boîte à outils IA organisée",
        "description": "Prompts, checklists, modèles et templates rangés pour retrouver vite ce qui marche et le réutiliser.",
        "order": 2,
    },
    {
        "number": "3",
        "title": "Plan d'action (90 jours)",
        "description": "Tu repars avec une roadmap pour continuer : contenus, leads, ventes, automatisations, sans dispersion.",
        "order": 3,
    },
]


STRIPE_CTA_PREFIXES_FORMATION = [
    "hero_buy_cta",
    "hero_side_card_cta",
    "pricing_cta",
    "final_cta",
]


def seed_formation(apps, schema_editor):
    FormationPageContent = apps.get_model("cms", "FormationPageContent")
    FormationTargetAudience = apps.get_model("cms", "FormationTargetAudience")
    FormationTimelinePhase = apps.get_model("cms", "FormationTimelinePhase")
    FormationTestimonial = apps.get_model("cms", "FormationTestimonial")
    FormationFAQ = apps.get_model("cms", "FormationFAQ")
    FormationWhatYouGetCard = apps.get_model("cms", "FormationWhatYouGetCard")
    Formation = apps.get_model("api", "Formation")

    # Singleton : remplir JSONField + stripe price IDs
    page, _ = FormationPageContent.objects.get_or_create(pk=1)
    if not page.hero_dashboard_skills:
        page.hero_dashboard_skills = HERO_DASHBOARD_SKILLS
    if not page.hero_user_stats:
        page.hero_user_stats = HERO_USER_STATS
    if not page.hero_features_labels:
        page.hero_features_labels = HERO_FEATURES_LABELS
    if not page.hero_bullets:
        page.hero_bullets = HERO_BULLETS
    if not page.what_you_get_gains:
        page.what_you_get_gains = WHAT_YOU_GET_GAINS
    if not page.what_you_get_avoids:
        page.what_you_get_avoids = WHAT_YOU_GET_AVOIDS

    active_formation = (
        Formation.objects.filter(is_active=True)
        .exclude(stripe_price_id__isnull=True).exclude(stripe_price_id="")
        .order_by("id").first()
    )
    price_id = active_formation.stripe_price_id if active_formation else ""
    if price_id:
        for prefix in STRIPE_CTA_PREFIXES_FORMATION:
            if not getattr(page, f"{prefix}_stripe_price_id", ""):
                setattr(page, f"{prefix}_stripe_price_id", price_id)

    page.save()

    # Target audiences
    if not FormationTargetAudience.objects.exists():
        for item in TARGET_AUDIENCES:
            FormationTargetAudience.objects.create(is_active=True, **item)

    # Timeline phases
    if not FormationTimelinePhase.objects.exists():
        for item in TIMELINE_PHASES:
            FormationTimelinePhase.objects.create(is_active=True, **item)

    # Testimonials
    if not FormationTestimonial.objects.exists():
        for item in TESTIMONIALS:
            FormationTestimonial.objects.create(is_active=True, **item)

    # FAQs
    if not FormationFAQ.objects.exists():
        for item in FAQS:
            FormationFAQ.objects.create(is_active=True, **item)

    # What you get cards (mini 3)
    if not FormationWhatYouGetCard.objects.exists():
        for item in WHAT_YOU_GET_CARDS:
            FormationWhatYouGetCard.objects.create(is_active=True, **item)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0008_formation_cms_extend"),
    ]
    operations = [migrations.RunPython(seed_formation, reverse_code=noop)]
