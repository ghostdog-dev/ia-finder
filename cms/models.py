from django.db import models


# =============================================================================
# Base Classes & Shared Helpers
# =============================================================================

class SingletonModel(models.Model):
    """Base for models that should only have one instance."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


CTA_KIND_CHOICES = [
    ("link", "Lien interne (navigation React Router)"),
    ("anchor", "Ancre locale (#section)"),
    ("external", "Lien externe (nouvel onglet)"),
    ("stripe", "Achat Stripe (checkout)"),
]


def _cta_fields(prefix, *, default_label="", default_kind="link", default_url=""):
    """
    Génère les 4 colonnes Django d'un CTA structuré.
    Usage : HomePageContent.add_to_class(... _cta_fields("hero_cta_primary", default_label="..."))
    Les sérializers aplatissent ensuite en {label, kind, url, stripe_price_id}.
    """
    return {
        f"{prefix}_label": models.CharField(max_length=150, default=default_label, blank=True),
        f"{prefix}_kind": models.CharField(
            max_length=16, choices=CTA_KIND_CHOICES, default=default_kind
        ),
        f"{prefix}_url": models.CharField(max_length=500, default=default_url, blank=True),
        f"{prefix}_stripe_price_id": models.CharField(max_length=100, default="", blank=True),
    }


# =============================================================================
# Global Site Content
# =============================================================================

class SiteGlobalContent(SingletonModel):
    site_name = models.CharField(max_length=100, default="IA Finder")
    site_tagline = models.CharField(max_length=200, default="Bibliothèque d'outils IA")
    footer_description = models.TextField(
        default="Votre plateforme de référence pour découvrir, comparer et maîtriser les meilleurs outils d'intelligence artificielle."
    )
    copyright_text = models.CharField(
        max_length=200,
        default="© IA Finder. Tous droits réservés.",
    )
    disclaimer_text = models.CharField(
        max_length=300,
        default="Site éducatif/informatif indépendant.",
    )
    contact_email = models.EmailField(default="contact@example.com")

    class Meta:
        db_table = "cms_siteglobalcontent"
        verbose_name = "Contenu global du site"
        verbose_name_plural = "Contenu global du site"

    def __str__(self):
        return self.site_name


# =============================================================================
# Home Page
# =============================================================================

class HomePageContent(SingletonModel):
    # -------------------------------------------------------------------------
    # HERO
    # -------------------------------------------------------------------------
    hero_eyebrow_text = models.TextField(
        default="Rejoignez une communauté de +150 000 personnes qui utilisent l'IA au quotidien.",
        blank=True,
        verbose_name="Hero · Phrase d'accroche (sous point vert)",
    )
    hero_badge_text = models.CharField(
        max_length=150,
        default="200 000+ visiteurs / mois",
        blank=True,
        verbose_name="Hero · Badge pastille uppercase",
    )
    hero_title = models.CharField(
        max_length=300,
        default="ChatGPT, Gemini, Grok… et bien plus encore.",
        verbose_name="Hero · Titre principal (utiliser « … » pour séparer les 2 lignes)",
    )
    hero_subtitle = models.TextField(
        default="Découvrez les meilleurs outils d'intelligence artificielle et apprenez à les maîtriser en 30 jours.",
        blank=True,
        verbose_name="Hero · Titre secondaire (gradient tri-couleur)",
    )
    hero_paragraph = models.TextField(
        default="Une home claire, une formation unique et IA Finder pour vous aider à choisir le bon outil et l'utiliser vraiment dans vos projets.",
        blank=True,
        verbose_name="Hero · Paragraphe sous titre gradient",
    )
    hero_bullets = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Hero · Liste à puces (JSON list of strings)",
    )
    hero_stats = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Hero · Stats (ex: [\"200+ outils IA référencés\", ...])",
    )
    hero_note = models.TextField(
        default="Aucun abonnement : paiement unique, accès à vie. La formation inclut IA Finder en version avancée pour retrouver facilement les outils que vous utilisez.",
        blank=True,
        verbose_name="Hero · Note fine print (sous les CTAs)",
    )

    # Hero CTA primaire
    hero_cta_primary_label = models.CharField(
        max_length=150, default="Rejoindre la formation IA 30 jours – 49,90 €", blank=True
    )
    hero_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    hero_cta_primary_url = models.CharField(max_length=500, default="/formation", blank=True)
    hero_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Hero CTA secondaire
    hero_cta_secondary_label = models.CharField(
        max_length=150, default="Explorer les outils IA (gratuit)", blank=True
    )
    hero_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    hero_cta_secondary_url = models.CharField(max_length=500, default="/ia-finder", blank=True)
    hero_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Hero right card
    hero_right_card_title = models.CharField(
        max_length=100, default="Outils IA", blank=True,
        verbose_name="Hero carte droite · Chip small (eyebrow)",
    )
    hero_right_card_chip_strong = models.CharField(
        max_length=100, default="Les plus connus", blank=True,
        verbose_name="Hero carte droite · Chip strong (après le small)",
    )
    hero_right_card_side_label = models.CharField(
        max_length=100, default="Comparaison & alternatives", blank=True,
        verbose_name="Hero carte droite · Label à droite de la chip row",
    )
    hero_right_card_subtitle = models.CharField(
        max_length=200,
        default="Retrouvez les incontournables (et leurs alternatives) en français :",
        blank=True,
        verbose_name="Hero carte droite · Titre long (au-dessus des logos)",
    )
    hero_right_card_footer_left = models.TextField(
        default="→ Découvrez 200+ outils et des alternatives par usage (texte, image, audio, business…).",
        blank=True,
        verbose_name="Hero carte droite · Footer gauche",
    )
    hero_right_card_description = models.TextField(
        default="Comparez, filtrez, et choisissez le bon outil pour votre besoin.",
        blank=True,
        verbose_name="Hero carte droite · Footer droite",
    )

    # Tool selections (M2M)
    hero_spotlight_tools = models.ManyToManyField(
        "api.AIFinderTool", blank=True, related_name="cms_hero_spotlight",
        verbose_name="Hero · Outils spotlight (8 recommandé)",
    )
    ia_finder_preview_tools = models.ManyToManyField(
        "api.AIFinderTool", blank=True, related_name="cms_finder_preview",
        verbose_name="IA Finder preview · Outils (3 recommandé)",
    )
    alternatives_preview_tools = models.ManyToManyField(
        "api.AIFinderTool", blank=True, related_name="cms_alternatives_preview",
        verbose_name="Alternatives preview · Outils (6 recommandé)",
    )
    partners_preview_partners = models.ManyToManyField(
        "api.Partenaire", blank=True, related_name="cms_home_partners_preview",
        verbose_name="Partenaires preview · Partenaires (3 recommandé)",
    )
    guides_featured_blogs = models.ManyToManyField(
        "api.Blog", blank=True, related_name="cms_home_guides",
        verbose_name="Guides · Articles de blog sélectionnés (3 recommandé)",
    )

    # -------------------------------------------------------------------------
    # SPONSORS (bandeau confiance)
    # -------------------------------------------------------------------------
    sponsors_label = models.CharField(
        max_length=200,
        default="Ressources IA utilisées par des équipes de tous horizons :",
        blank=True,
        verbose_name="Sponsors · Label à gauche du bandeau",
    )

    # -------------------------------------------------------------------------
    # HOW IT WORKS
    # -------------------------------------------------------------------------
    how_it_works_title = models.CharField(
        max_length=200, default="Comment ça marche (simple et rapide)", blank=True
    )
    how_it_works_description = models.TextField(
        default="Vous explorez les outils, vous suivez la méthode 30 jours, et vous appliquez sur des cas concrets (contenu, leads, ventes, automatisation).",
        blank=True,
    )
    how_it_works_cta_primary_label = models.CharField(
        max_length=150, default="Voir la formation – 49,90 €", blank=True
    )
    how_it_works_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    how_it_works_cta_primary_url = models.CharField(max_length=500, default="/formation", blank=True)
    how_it_works_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    how_it_works_cta_secondary_label = models.CharField(
        max_length=150, default="Explorer l'IA Finder", blank=True
    )
    how_it_works_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    how_it_works_cta_secondary_url = models.CharField(max_length=500, default="/ia-finder", blank=True)
    how_it_works_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # FORMATION PREVIEW
    # -------------------------------------------------------------------------
    formation_preview_title = models.CharField(
        max_length=200, default="Formation IA · Maîtriser l'IA en 30 jours", blank=True
    )
    formation_preview_description = models.TextField(
        default="Une formation concrète, orientée business, pour utiliser ChatGPT, Gemini, Grok, Claude et d'autres IA dans votre quotidien : contenu, prospection, automatisation, organisation.",
        blank=True,
    )
    formation_preview_header_cta_primary_label = models.CharField(
        max_length=150, default="Accéder à la formation – 49,90 €", blank=True
    )
    formation_preview_header_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    formation_preview_header_cta_primary_url = models.CharField(max_length=500, default="/formation", blank=True)
    formation_preview_header_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    formation_preview_header_cta_secondary_label = models.CharField(
        max_length=150, default="Voir le programme complet", blank=True
    )
    formation_preview_header_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="anchor"
    )
    formation_preview_header_cta_secondary_url = models.CharField(max_length=500, default="/formation#programme", blank=True)
    formation_preview_header_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Shell gauche
    formation_preview_kicker = models.CharField(
        max_length=150, default="Programme en ligne · Accès à vie", blank=True
    )
    formation_preview_program_title = models.CharField(
        max_length=300,
        default="Maîtrisez l'IA sans jargon technique, en moins de 30 jours.",
        blank=True,
    )
    formation_preview_program_description = models.TextField(
        default="Chaque jour, un module court et actionnable pour intégrer l'IA dans votre activité : écrire plus vite, trouver des idées, structurer des offres, répondre à vos clients, et tester les bons outils sans y passer des heures.",
        blank=True,
    )
    formation_preview_features = models.JSONField(
        default=list, blank=True,
        verbose_name="Formation preview · Liste features (JSON list of strings)",
    )

    formation_preview_main_cta_label = models.CharField(
        max_length=150, default="Rejoindre la formation maintenant", blank=True
    )
    formation_preview_main_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    formation_preview_main_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    formation_preview_main_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    formation_preview_guide_cta_label = models.CharField(
        max_length=150, default="Lire un guide avant de se lancer", blank=True
    )
    formation_preview_guide_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    formation_preview_guide_cta_url = models.CharField(max_length=500, default="/blog", blank=True)
    formation_preview_guide_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    formation_preview_rating = models.CharField(max_length=20, default="4,9 / 5", blank=True)
    formation_preview_rating_label = models.CharField(max_length=50, default="avis vérifiés", blank=True)
    formation_preview_used_label = models.CharField(
        max_length=200,
        default="Plus de 200 000 personnes ont déjà utilisé nos contenus",
        blank=True,
    )

    # Shell droit – offer-card
    formation_preview_price = models.CharField(max_length=20, default="49,90 €")
    formation_preview_original_price = models.CharField(max_length=20, default="99,00 €", blank=True)
    formation_preview_discount_label = models.CharField(max_length=50, default="-50% Lancement", blank=True)
    formation_preview_offer_sub = models.TextField(
        default="Objectif : rentabiliser l'IA en moins de 30 jours sur des tâches réelles (prospection, contenu, automatisation, offres, organisation…).",
        blank=True,
    )

    formation_preview_offer_cta_label = models.CharField(
        max_length=150, default="Accéder immédiatement à la formation", blank=True
    )
    formation_preview_offer_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    formation_preview_offer_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    formation_preview_offer_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    formation_preview_disclaimer = models.TextField(
        default="Paiement unique. Aucun abonnement. Accès garanti même si les outils évoluent. Formation mise à jour régulièrement.",
        blank=True,
    )

    # Shell droit – calendar + mini-preview
    formation_preview_calendar_title = models.CharField(
        max_length=100, default="Calendrier de progression", blank=True
    )
    formation_preview_calendar_progress = models.IntegerField(default=72)
    formation_preview_calendar_legend_done = models.CharField(max_length=30, default="validé", blank=True)
    formation_preview_calendar_legend_next = models.CharField(max_length=30, default="en cours", blank=True)
    formation_preview_calendar_legend_todo = models.CharField(max_length=30, default="à faire", blank=True)
    formation_preview_mini_preview = models.JSONField(
        default=list, blank=True,
        verbose_name="Formation preview · Mini-cards (JSON list of {k, v})",
    )

    # -------------------------------------------------------------------------
    # IA FINDER PREVIEW
    # -------------------------------------------------------------------------
    ia_finder_preview_title = models.CharField(
        max_length=200, default="IA Finder · Bibliothèque d'outils IA", blank=True
    )
    ia_finder_preview_description = models.TextField(
        default="Explorez les meilleurs outils IA en français avec des fiches claires : captures d'écran, cas d'usage, prix indicatifs et lien direct. IA Finder vous évite d'ouvrir 20 onglets.",
        blank=True,
    )
    ia_finder_preview_footer_text = models.TextField(
        default="IA Finder est accessible gratuitement pour explorer les outils. En rejoignant la formation, vous débloquez une utilisation guidée des outils, des prompts prêts à l'emploi et un plan d'action sur 30 jours.",
        blank=True,
    )
    ia_finder_preview_placeholder_text = models.CharField(
        max_length=100, default="Aperçu de l'interface {name}", blank=True,
        help_text="Placeholder affiché si l'outil n'a pas d'image. Utilisez {name} pour insérer le nom de l'outil.",
    )
    ia_finder_preview_card_cta_label = models.CharField(
        max_length=100, default="Découvrir la fiche IA Finder", blank=True,
    )

    ia_finder_preview_header_cta_primary_label = models.CharField(
        max_length=150, default="Accéder à IA Finder (gratuit)", blank=True
    )
    ia_finder_preview_header_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    ia_finder_preview_header_cta_primary_url = models.CharField(max_length=500, default="/ia-finder", blank=True)
    ia_finder_preview_header_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    ia_finder_preview_header_cta_secondary_label = models.CharField(
        max_length=150, default="Voir la formation", blank=True
    )
    ia_finder_preview_header_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    ia_finder_preview_header_cta_secondary_url = models.CharField(max_length=500, default="/formation", blank=True)
    ia_finder_preview_header_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # ALTERNATIVES PREVIEW
    # -------------------------------------------------------------------------
    alternatives_preview_title = models.CharField(
        max_length=200, default="Alternatives à ChatGPT · Outils spécialisés", blank=True,
    )
    alternatives_preview_description = models.TextField(
        default="Une sélection claire des outils IA les plus utiles selon votre besoin : rédaction longue, recherche, image, code, business…",
        blank=True,
    )

    alternatives_preview_header_cta_primary_label = models.CharField(
        max_length=150, default="Voir toutes les alternatives", blank=True
    )
    alternatives_preview_header_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    alternatives_preview_header_cta_primary_url = models.CharField(max_length=500, default="/alternatives", blank=True)
    alternatives_preview_header_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    alternatives_preview_header_cta_secondary_label = models.CharField(
        max_length=150, default="Explorer l'IA Finder", blank=True
    )
    alternatives_preview_header_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    alternatives_preview_header_cta_secondary_url = models.CharField(max_length=500, default="/ia-finder", blank=True)
    alternatives_preview_header_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # GUIDES
    # -------------------------------------------------------------------------
    guides_title = models.CharField(
        max_length=200,
        default="Guides & ressources pour utiliser l'IA au quotidien",
        blank=True,
    )
    guides_description = models.TextField(
        default="Des guides pratiques : prompts, méthodes, checklists et bonnes pratiques pour gagner du temps et éviter les pièges.",
        blank=True,
    )
    guides_card_cta_label = models.CharField(max_length=50, default="Lire →", blank=True)

    guides_header_cta_primary_label = models.CharField(
        max_length=150, default="Voir tous les guides", blank=True
    )
    guides_header_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    guides_header_cta_primary_url = models.CharField(max_length=500, default="/blog", blank=True)
    guides_header_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    guides_header_cta_secondary_label = models.CharField(
        max_length=150, default="Voir la formation", blank=True
    )
    guides_header_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    guides_header_cta_secondary_url = models.CharField(max_length=500, default="/formation", blank=True)
    guides_header_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # TESTIMONIALS / AVIS
    # -------------------------------------------------------------------------
    testimonials_title = models.CharField(
        max_length=200, default="Avis d'utilisateurs de la formation", blank=True
    )
    testimonials_description = models.TextField(
        default="Des retours \"réels\" : clairs, humains, orientés usage. L'objectif n'est pas de faire joli — c'est de vous faire passer à l'action.",
        blank=True,
    )

    testimonials_cta_primary_label = models.CharField(
        max_length=150, default="Rejoindre la formation – 49,90 €", blank=True
    )
    testimonials_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    testimonials_cta_primary_url = models.CharField(max_length=500, default="/formation", blank=True)
    testimonials_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    testimonials_cta_secondary_label = models.CharField(
        max_length=150, default="Voir le programme", blank=True
    )
    testimonials_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="anchor"
    )
    testimonials_cta_secondary_url = models.CharField(max_length=500, default="/formation#programme", blank=True)
    testimonials_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # PARTNERS
    # -------------------------------------------------------------------------
    partners_title = models.CharField(
        max_length=200, default="Partenaires IA & offres exclusives", blank=True
    )
    partners_description = models.TextField(
        default="Nous sélectionnons des outils IA, SaaS et services complémentaires avec des offres négociées pour la communauté ChatGPT.fr / IA Finder.",
        blank=True,
    )

    partners_header_cta_primary_label = models.CharField(
        max_length=150, default="Voir les offres", blank=True
    )
    partners_header_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    partners_header_cta_primary_url = models.CharField(max_length=500, default="/partenaires", blank=True)
    partners_header_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    partners_header_cta_secondary_label = models.CharField(
        max_length=150, default="Proposer un partenariat", blank=True
    )
    partners_header_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="link"
    )
    partners_header_cta_secondary_url = models.CharField(max_length=500, default="/partenaires", blank=True)
    partners_header_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # FINAL CTA
    # -------------------------------------------------------------------------
    final_cta_title = models.CharField(
        max_length=300, default="Prêt à passer de la curiosité à l'action ?", blank=True
    )
    final_cta_description = models.TextField(
        default="Explorez les outils IA pour voir ce qui existe, puis suivez la formation 30 jours pour les intégrer réellement dans votre quotidien et obtenir un résultat concret.",
        blank=True,
    )

    final_cta_primary_label = models.CharField(
        max_length=150, default="Rejoindre la formation IA 30 jours – 49,90 €", blank=True
    )
    final_cta_primary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe"
    )
    final_cta_primary_url = models.CharField(max_length=500, default="/formation", blank=True)
    final_cta_primary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    final_cta_secondary_label = models.CharField(
        max_length=150, default="Explorer les outils IA (gratuit)", blank=True
    )
    final_cta_secondary_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="anchor"
    )
    final_cta_secondary_url = models.CharField(max_length=500, default="#ia-finder", blank=True)
    final_cta_secondary_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # SEO
    # -------------------------------------------------------------------------
    meta_title = models.CharField(
        max_length=200,
        default="IA Finder - Découvrez les meilleurs outils d'intelligence artificielle",
        blank=True,
    )
    meta_description = models.TextField(
        default="Explorez gratuitement les meilleurs outils IA en français. Comparez, filtrez et choisissez parmi 123+ solutions d'intelligence artificielle pour booster votre productivité.",
        blank=True,
    )

    # -------------------------------------------------------------------------
    # DEPRECATED fields (kept for migration-safety; serializers do not expose them)
    # -------------------------------------------------------------------------
    hero_cta_primary_label_legacy = models.CharField(max_length=100, default="", blank=True)
    hero_cta_secondary_label_legacy = models.CharField(max_length=100, default="", blank=True)
    hero_user_badge = models.CharField(max_length=100, default="", blank=True)
    hero_supporting_text = models.TextField(default="", blank=True)
    trust_bar_label = models.CharField(max_length=100, default="", blank=True)
    formation_preview_cta_label = models.CharField(max_length=100, default="", blank=True)
    final_cta_button_label = models.CharField(max_length=100, default="", blank=True)

    class Meta:
        db_table = "cms_homepagecontent"
        verbose_name = "Page d'accueil"
        verbose_name_plural = "Page d'accueil"

    def __str__(self):
        return "Contenu de la page d'accueil"


class HomeTestimonial(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    quote = models.TextField()
    stars = models.IntegerField(default=5)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_hometestimonial"
        verbose_name = "Témoignage (accueil)"
        verbose_name_plural = "Témoignages (accueil)"
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} – {self.role}"


GUIDE_COVER_CHOICES = [
    ("lines", "Lignes (3 barres)"),
    ("kpi", "KPI (3 cartes)"),
    ("task", "Tâches (3 lignes avec puces)"),
]


class HomeGuideCard(models.Model):
    category = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    description = models.TextField()
    read_time = models.CharField(max_length=50)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    cover_variant = models.CharField(
        max_length=10, choices=GUIDE_COVER_CHOICES, default="lines",
        verbose_name="Variante de cover visuelle",
    )
    cover_kpis = models.JSONField(
        default=list, blank=True,
        verbose_name="Données KPI si variante = kpi (liste de {b, span})",
        help_text='Ex: [{"b": "+", "span": "Leads"}, {"b": "✓", "span": "Tunnel"}]',
    )

    # CTA structuré
    cta_label = models.CharField(max_length=100, default="Lire", blank=True)
    cta_kind = models.CharField(max_length=16, choices=CTA_KIND_CHOICES, default="link")
    cta_url = models.CharField(max_length=500, default="/blog", blank=True)
    cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Legacy
    link = models.CharField(max_length=200, default="/blog", blank=True)

    class Meta:
        db_table = "cms_homeguidecard"
        verbose_name = "Carte guide (accueil)"
        verbose_name_plural = "Cartes guides (accueil)"
        ordering = ["order"]

    def __str__(self):
        return self.title


class HomeTrustLogo(models.Model):
    image = models.ImageField(upload_to="cms/trust-logos/")
    alt_text = models.CharField(max_length=100)
    url = models.URLField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_hometrustlogo"
        verbose_name = "Logo partenaire (barre de confiance — legacy)"
        verbose_name_plural = "Logos partenaires (barre de confiance — legacy)"
        ordering = ["order"]

    def __str__(self):
        return self.alt_text


class HomeSponsor(models.Model):
    """Logo sponsor du bandeau `.sponsors` (remplace `TRUST_BRANDS` hardcodé côté front)."""
    name = models.CharField(max_length=100)
    logo_light = models.ImageField(
        upload_to="cms/sponsors/light/", blank=True, null=True,
        verbose_name="Logo pour thème clair",
    )
    logo_dark = models.ImageField(
        upload_to="cms/sponsors/dark/", blank=True, null=True,
        verbose_name="Logo pour thème sombre (optionnel)",
    )
    url = models.URLField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_homesponsor"
        verbose_name = "Sponsor (bandeau confiance)"
        verbose_name_plural = "Sponsors (bandeau confiance)"
        ordering = ["order"]

    def __str__(self):
        return self.name


class HomeHowItWorksStep(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    number_label = models.CharField(
        max_length=4, blank=True, default="",
        help_text="Ex. ①②③. Vide → auto-généré depuis l'ordre.",
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_homehowitworksstep"
        verbose_name = "Étape « Comment ça marche »"
        verbose_name_plural = "Étapes « Comment ça marche »"
        ordering = ["order"]

    def __str__(self):
        return self.title


# =============================================================================
# Formation Page
# =============================================================================

class FormationPageContent(SingletonModel):
    # -------------------------------------------------------------------------
    # HERO
    # -------------------------------------------------------------------------
    hero_title = models.TextField(
        default="Maîtrisez l'intelligence artificielle en 30 jours, sans jargon ni perte de temps.",
        verbose_name="Hero · Titre",
    )
    hero_title_highlight = models.CharField(
        max_length=100, blank=True, default="intelligence artificielle",
        verbose_name="Hero · Mot/expression à surligner en gradient",
        help_text="Portion exacte du titre à mettre en valeur (insensible à la casse).",
    )
    hero_subtitle = models.TextField(
        default="Une formation ultra-pratique, orientée business, pour utiliser l'IA (ChatGPT, Gemini, Grok, Claude…) dans votre quotidien : productivité, contenu, leads, ventes et automatisation.",
        blank=True,
    )
    hero_bullets = models.JSONField(default=list, blank=True)
    hero_badge_text = models.CharField(
        max_length=200,
        default="🌟 Offre spéciale · {price} au lieu de {original_price} · Accès à vie",
        blank=True,
        help_text="Placeholders disponibles : {price}, {original_price}, {discount_badge}.",
    )
    hero_user_stats = models.JSONField(
        default=list,
        blank=True,
        help_text='Ex: ["+200 000 utilisateurs", "Paiement unique", "Mises à jour incluses", "Accès à vie"]',
    )

    # Hero CTA principal (achat Stripe)
    hero_buy_cta_label = models.CharField(
        max_length=150, default="Accéder à la formation — 49,90 €", blank=True,
    )
    hero_buy_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe",
    )
    hero_buy_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    hero_buy_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Hero CTA secondaire (voir le programme)
    hero_see_program_cta_label = models.CharField(
        max_length=150, default="Voir le programme (30 jours)", blank=True,
    )
    hero_see_program_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="anchor",
    )
    hero_see_program_cta_url = models.CharField(max_length=500, default="#programme", blank=True)
    hero_see_program_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Hero side card (offre + bouton secondaire)
    hero_offer_sub = models.TextField(
        default="Objectif : rentabiliser l'IA sur des tâches réelles (prospection, contenu, automatisation, offres, organisation…).",
        blank=True,
        verbose_name="Hero · Texte sous le prix (carte droite)",
    )
    hero_side_card_cta_label = models.CharField(
        max_length=150, default="Je rejoins maintenant", blank=True,
    )
    hero_side_card_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe",
    )
    hero_side_card_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    hero_side_card_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Hero dashboard (carte droite, mini mockup)
    hero_dashboard_title = models.CharField(
        max_length=100, default="Mini dashboard", blank=True,
    )
    hero_dashboard_subtitle = models.CharField(
        max_length=100, default="Aperçu progression", blank=True,
    )
    hero_dashboard_progress_label = models.CharField(
        max_length=60, default="Progression", blank=True,
    )
    hero_dashboard_progress_description = models.CharField(
        max_length=200, default="Badges de compétences validés au fil des jours.", blank=True,
    )
    hero_dashboard_progress_percent = models.IntegerField(default=72)
    hero_dashboard_skills = models.JSONField(
        default=list, blank=True,
        verbose_name="Hero · Compétences dashboard (JSON)",
        help_text='Ex: [{"label": "Prompts parfaits", "done": true}, ...]',
    )

    # -------------------------------------------------------------------------
    # PRICING STATIC (referenced depuis plusieurs sections)
    # -------------------------------------------------------------------------
    price = models.CharField(max_length=20, default="49,90 €")
    original_price = models.CharField(max_length=20, default="99 €")
    discount_badge = models.CharField(max_length=50, default="-50% LANCEMENT")
    security_text = models.CharField(max_length=200, default="Paiement sécurisé. Aucun abonnement.")
    hero_features_labels = models.JSONField(default=list, blank=True)

    # -------------------------------------------------------------------------
    # TARGET AUDIENCE
    # -------------------------------------------------------------------------
    target_title = models.CharField(
        max_length=200,
        default="À qui s'adresse cette formation IA ?",
        blank=True,
    )
    target_description = models.TextField(
        default='Pas besoin d\'être "tech". Le programme est conçu pour des résultats concrets : gagner du temps, produire plus vite, convertir mieux, automatiser intelligemment.',
        blank=True,
    )

    # -------------------------------------------------------------------------
    # PROGRAM TIMELINE
    # -------------------------------------------------------------------------
    program_title = models.CharField(
        max_length=300,
        default="Le programme complet — 30 jours, 5 blocs, des résultats visibles",
        blank=True,
    )
    program_description = models.TextField(
        default="Chaque bloc est pensé comme un sprint : vous repartez avec des livrables (prompts, scripts, contenus, pages, séquences) directement utilisables.",
        blank=True,
    )
    program_phase_prefix = models.CharField(
        max_length=30, default="Phase", blank=True,
        help_text='Préfixe affiché avant le n° de phase. Ex: "Phase 1".',
    )
    program_default_pill_label = models.CharField(
        max_length=100, default="Compétence validée", blank=True,
        help_text="Libellé affiché sur la pill d'une phase si link_label n'est pas renseigné (on ajoute ✓ au rendu).",
    )
    program_cta_label = models.CharField(
        max_length=150, default="Je veux ce programme complet", blank=True,
    )
    program_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="anchor",
    )
    program_cta_url = models.CharField(max_length=500, default="#pricing", blank=True)
    program_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # TESTIMONIALS (FORMATION)
    # -------------------------------------------------------------------------
    testimonials_title = models.CharField(
        max_length=200,
        default="Ils ont suivi la formation — retours réels",
        blank=True,
    )
    testimonials_description = models.TextField(
        default="Des avis simples et honnêtes — ce qui a changé pour eux (temps gagné, clarté, résultats).",
        blank=True,
    )

    # -------------------------------------------------------------------------
    # PRICING SECTION
    # -------------------------------------------------------------------------
    pricing_title = models.CharField(
        max_length=200,
        default="Une offre simple : paiement unique, accès à vie",
        blank=True,
    )
    pricing_description = models.TextField(
        default="Un seul client signé en plus, ou quelques heures gagnées par semaine, suffit à rentabiliser 49,90 €.",
        blank=True,
    )
    pricing_kicker = models.CharField(
        max_length=100, default="✨ Offre actuelle", blank=True,
    )
    pricing_price_suffix = models.CharField(
        max_length=100, default="TTC · paiement unique", blank=True,
    )
    pricing_old_meta = models.CharField(
        max_length=150, default="Accès à vie · Mises à jour incluses", blank=True,
    )
    pricing_cta_label = models.CharField(
        max_length=150, default="Rejoindre la formation maintenant", blank=True,
    )
    pricing_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe",
    )
    pricing_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    pricing_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)
    pricing_cta_note = models.CharField(
        max_length=200,
        default="Paiement sécurisé · Aucun abonnement · Accès garanti à vie",
        blank=True,
    )
    pricing_gains_title = models.CharField(max_length=100, default="Ce que tu gagnes", blank=True)
    pricing_avoids_title = models.CharField(max_length=100, default="Ce que tu évites", blank=True)

    # -------------------------------------------------------------------------
    # WHAT YOU GET
    # -------------------------------------------------------------------------
    what_you_get_title = models.CharField(
        max_length=200,
        default="Concrètement, ce que tu obtiens",
        blank=True,
    )
    what_you_get_description = models.TextField(
        default="Des modules courts, des modèles réutilisables et une méthode claire pour appliquer l'IA immédiatement.",
        blank=True,
    )
    what_you_get_gains = models.JSONField(default=list, blank=True)
    what_you_get_avoids = models.JSONField(default=list, blank=True)

    # -------------------------------------------------------------------------
    # FAQ
    # -------------------------------------------------------------------------
    faq_title = models.CharField(max_length=200, default="Questions fréquentes")
    faq_description = models.TextField(
        default="Réponses aux objections classiques pour décider vite et sereinement.",
        blank=True,
    )

    # -------------------------------------------------------------------------
    # FINAL CTA
    # -------------------------------------------------------------------------
    final_cta_title = models.CharField(
        max_length=300,
        default="Décider maintenant, c'est gagner du temps plus tôt.",
        blank=True,
    )
    final_cta_description = models.TextField(
        default="En 30 jours, tu mets en place un système IA clair : prompts testés, contenus, leads, ventes et automatisations. L'IA ne remplace pas ton travail — elle démultiplie ton impact.",
        blank=True,
    )
    final_cta_label = models.CharField(
        max_length=150, default="Rejoindre la formation IA 30 jours — 49,90 €", blank=True,
    )
    final_cta_kind = models.CharField(
        max_length=16, choices=CTA_KIND_CHOICES, default="stripe",
    )
    final_cta_url = models.CharField(max_length=500, default="/formation", blank=True)
    final_cta_stripe_price_id = models.CharField(max_length=100, default="", blank=True)

    # Legacy (conservé pour migration-safety, ignoré côté front)
    final_cta_button_label = models.CharField(max_length=100, default="", blank=True)

    # -------------------------------------------------------------------------
    # SEO
    # -------------------------------------------------------------------------
    meta_title = models.CharField(
        max_length=200,
        default="Formation - Maîtrisez l'IA en 30 jours | ChatGPT.fr",
        blank=True,
    )
    meta_description = models.TextField(
        default="Accédez à la formation et apprenez à utiliser l'IA en seulement 30 jours.",
        blank=True,
    )

    class Meta:
        db_table = "cms_formationpagecontent"
        verbose_name = "Page formation"
        verbose_name_plural = "Page formation"

    def __str__(self):
        return "Contenu de la page formation"


LUCIDE_ICON_CHOICES = [
    ("Brain", "Brain"),
    ("Briefcase", "Briefcase"),
    ("Building2", "Building2"),
    ("Code", "Code"),
    ("GraduationCap", "Graduation Cap"),
    ("Lightbulb", "Lightbulb"),
    ("Palette", "Palette"),
    ("PenTool", "Pen Tool"),
    ("Rocket", "Rocket"),
    ("Search", "Search"),
    ("Settings", "Settings"),
    ("Sparkles", "Sparkles"),
    ("Target", "Target"),
    ("TrendingUp", "Trending Up"),
    ("User", "User"),
    ("Users", "Users"),
    ("Zap", "Zap"),
]


class FormationTargetAudience(models.Model):
    icon_name = models.CharField(max_length=50, choices=LUCIDE_ICON_CHOICES, default="sparkles")
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_formationtargetaudience"
        verbose_name = "Public cible (formation)"
        verbose_name_plural = "Publics cibles (formation)"
        ordering = ["order"]

    def __str__(self):
        return self.title


class FormationTimelinePhase(models.Model):
    days = models.CharField(max_length=50)
    color = models.CharField(max_length=50)
    dot_color = models.CharField(max_length=50)
    title = models.CharField(max_length=200)
    description = models.TextField()
    badges = models.JSONField(default=list, blank=True)
    bullets = models.JSONField(default=list, blank=True)
    link_label = models.CharField(max_length=100, default="", blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_formationtimelinephase"
        verbose_name = "Phase du programme (formation)"
        verbose_name_plural = "Phases du programme (formation)"
        ordering = ["order"]

    def __str__(self):
        return f"{self.days} – {self.title}"


class FormationTestimonial(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    quote = models.TextField()
    stars = models.IntegerField(default=5)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_formationtestimonial"
        verbose_name = "Témoignage (formation)"
        verbose_name_plural = "Témoignages (formation)"
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} – {self.role}"


class FormationFAQ(models.Model):
    question = models.TextField()
    answer = models.TextField()
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_formationfaq"
        verbose_name = "FAQ (formation)"
        verbose_name_plural = "FAQ (formation)"
        ordering = ["order"]

    def __str__(self):
        return self.question[:80]


class FormationWhatYouGetCard(models.Model):
    number = models.CharField(max_length=10)
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cms_formationwhatyougetcard"
        verbose_name = "Carte « Ce que vous obtenez » (formation)"
        verbose_name_plural = "Cartes « Ce que vous obtenez » (formation)"
        ordering = ["order"]

    def __str__(self):
        return f"{self.number}. {self.title}"


# =============================================================================
# Blog Page
# =============================================================================

class BlogPageContent(SingletonModel):
    title = models.CharField(max_length=200, default="Blog IA Français", blank=True)
    description = models.TextField(
        default="Explorez gratuitement notre blog IA en français. Découvrez les dernières actualités, tutoriels détaillés, analyses et conseils pratiques.",
        blank=True,
    )
    empty_state_text = models.CharField(
        max_length=200,
        default="Aucun article trouvé pour cette catégorie.",
        blank=True,
    )
    meta_title = models.CharField(
        max_length=200,
        default="Blog - L'IA en Français | ChatGPT.fr",
        blank=True,
    )
    meta_description = models.TextField(
        default="Visitez notre blog : actualités IA, tutoriels, analyses et conseils pour maîtriser l'intelligence artificielle.",
        blank=True,
    )

    class Meta:
        db_table = "cms_blogpagecontent"
        verbose_name = "Page blog"
        verbose_name_plural = "Page blog"

    def __str__(self):
        return "Contenu de la page blog"


# =============================================================================
# Partners Page
# =============================================================================

class PartnersPageContent(SingletonModel):
    badge_text = models.CharField(max_length=100, default="Offres exclusives", blank=True)
    title = models.CharField(max_length=200, default="Nos Partenaires", blank=True)
    description = models.TextField(
        default="Profitez d'offres et réductions exclusives grâce à nos partenaires premium.",
        blank=True,
    )
    stats_partners_label = models.CharField(max_length=100, default="Partenaires premium", blank=True)
    stats_discount_value = models.CharField(max_length=20, default="-20%", blank=True)
    stats_discount_label = models.CharField(max_length=100, default="De réduction", blank=True)
    stats_users_value = models.CharField(max_length=20, default="100%", blank=True)
    stats_users_label = models.CharField(max_length=100, default="Utilisateurs satisfaits", blank=True)
    bottom_cta_title = models.CharField(max_length=200, default="Devenez partenaire", blank=True)
    bottom_cta_description = models.TextField(
        default="Vous êtes un éditeur d'outil IA ? Rejoignez notre réseau de partenaires et touchez des milliers d'utilisateurs qualifiés.",
        blank=True,
    )
    bottom_cta_button_label = models.CharField(max_length=100, default="Contactez-nous", blank=True)
    meta_title = models.CharField(
        max_length=200,
        default="ChatGPT.fr - Partenaires | Offres & Réductions Exclusives",
        blank=True,
    )
    meta_description = models.TextField(
        default="Profitez de réductions exclusives grâce à nos partenaires premium.",
        blank=True,
    )

    class Meta:
        db_table = "cms_partnerspagecontent"
        verbose_name = "Page partenaires"
        verbose_name_plural = "Page partenaires"

    def __str__(self):
        return "Contenu de la page partenaires"


# =============================================================================
# Alternatives Page
# =============================================================================

class AlternativesPageContent(SingletonModel):
    badge_text = models.CharField(max_length=100, default="Alternatives spécialisées", blank=True)
    title = models.CharField(max_length=200, default="Alternatives ChatGPT", blank=True)
    description = models.TextField(
        default="Découvrez les alternatives à ChatGPT spécialisés par domaine. Chaque outil est optimisé pour un usage spécifique.",
        blank=True,
    )
    cta_title = models.CharField(
        max_length=200,
        default="Vous ne trouvez pas ce que vous cherchez ?",
        blank=True,
    )
    cta_description = models.TextField(
        default="Explorez notre bibliothèque complète de plus de 1500 outils IA",
        blank=True,
    )
    cta_button_label = models.CharField(max_length=100, default="Explorer tous les outils", blank=True)
    meta_title = models.CharField(
        max_length=200,
        default="Alternatives ChatGPT - Outils IA Spécialisés | ChatGPT.fr",
        blank=True,
    )
    meta_description = models.TextField(
        default="Découvrez les alternatives à ChatGPT : outils IA spécialisés par domaine.",
        blank=True,
    )

    class Meta:
        db_table = "cms_alternativespagecontent"
        verbose_name = "Page alternatives"
        verbose_name_plural = "Page alternatives"

    def __str__(self):
        return "Contenu de la page alternatives"


# =============================================================================
# IA Finder Page
# =============================================================================

class IAFinderPageContent(SingletonModel):
    title = models.CharField(
        max_length=200,
        default="IA Finder : bibliothèque d'outils IA en français",
        blank=True,
    )
    description = models.TextField(
        default="Comparez, filtrez et choisissez parmi des outils IA (texte, image, audio, code, design, e-commerce...).",
        blank=True,
    )
    meta_title = models.CharField(
        max_length=200,
        default="IA Finder - Explorez les meilleurs outils IA",
        blank=True,
    )
    meta_description = models.TextField(
        default="Comparez, filtrez et choisissez parmi 123+ outils IA en français.",
        blank=True,
    )

    class Meta:
        db_table = "cms_iafinderpagecontent"
        verbose_name = "Page IA Finder"
        verbose_name_plural = "Page IA Finder"

    def __str__(self):
        return "Contenu de la page IA Finder"
