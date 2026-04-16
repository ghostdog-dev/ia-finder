from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
import uuid


class User(AbstractUser):
    """Modèle utilisateur personnalisé avec tous les champs supplémentaires"""
    is_email_verified = models.BooleanField(default=False)
    email_verification_token = models.UUIDField(default=uuid.uuid4, editable=False)
    reset_code = models.CharField(max_length=256, null=True, blank=True)
    reset_code_expires = models.DateTimeField(null=True, blank=True)

    # Stripe & Abonnements
    stripe_customer_id = models.CharField(max_length=255, null=True, blank=True)
    active_subscription_price_ids = models.JSONField(default=list)
    purchased_price_ids = models.JSONField(default=list)

    # Limites & Usage
    daily_requests_count = models.IntegerField(default=0)
    daily_tokens_used = models.IntegerField(default=0)
    daily_image_requests_count = models.IntegerField(default=0)
    monthly_requests_count = models.IntegerField(default=0)
    monthly_tokens_used = models.IntegerField(default=0)
    monthly_image_requests_count = models.IntegerField(default=0)
    last_daily_reset = models.DateField(auto_now_add=True)
    last_monthly_reset = models.DateField(auto_now_add=True)
    purchased_tokens_remaining = models.IntegerField(default=0)
    purchased_images_remaining = models.IntegerField(default=0)

    # Personnalisation
    ai_favorites = models.JSONField(default=list)
    formation_progress = models.JSONField(default=dict)
    profile_picture = models.ImageField(
        upload_to='profiles/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )
    default_collection_id = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.username

    class Meta:
        db_table = 'api_user'


class Formation(models.Model):
    """Formation disponible (30j, guide gratuit, etc.)"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=100, null=True, blank=True)
    icon_emoji = models.CharField(max_length=10, null=True, blank=True)
    duration = models.CharField(max_length=50, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    stripe_price_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Champs pour le frontend
    price = models.CharField(max_length=50, null=True, blank=True)  # "297€"
    instructor = models.CharField(max_length=100, null=True, blank=True)
    instructor_bio = models.TextField(null=True, blank=True)  # Bio complète de l'instructeur
    instructor_image = models.ImageField(
        upload_to='instructors/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )
    instructor_title = models.CharField(max_length=200, null=True, blank=True)  # "Expert en Intelligence Artificielle"
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0.0)
    students_count = models.IntegerField(default=0)
    image = models.ImageField(
        upload_to='formations/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )

    # Champs pour les sections de la page
    badge_text = models.CharField(max_length=100, null=True, blank=True)  # "Formation premium"
    features_title = models.CharField(max_length=200, null=True, blank=True)  # Titre section "leviers"
    features_subtitle = models.TextField(null=True, blank=True)  # Sous-titre section "leviers"
    experience_title = models.CharField(max_length=200, null=True, blank=True)  # Titre section "expérience"
    experience_subtitle = models.TextField(null=True, blank=True)
    roadmap_title = models.CharField(max_length=200, null=True, blank=True)  # "De l'idée aux ventes en 14 jours"

    # Tags/badges additionnels (JSON array)
    highlight_badges = models.JSONField(default=list, blank=True)  # ["Garantie satisfaction", "Vidéos courtes"]

    # SEO
    meta_title = models.CharField(max_length=200, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'formation_formation'
        ordering = ['id']


class FormationFeature(models.Model):
    """Points forts / Leviers d'une formation (selling points)"""
    ICON_CHOICES = [
        ('wand2', 'Baguette magique'),
        ('target', 'Cible'),
        ('shield-check', 'Bouclier'),
        ('line-chart', 'Graphique'),
        ('rocket', 'Fusée'),
        ('sparkles', 'Étoiles'),
        ('zap', 'Éclair'),
        ('users', 'Utilisateurs'),
        ('check-circle', 'Validé'),
        ('play', 'Play'),
    ]

    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='features')
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, choices=ICON_CHOICES, default='sparkles')
    accent_color = models.CharField(max_length=100, null=True, blank=True)  # "from-purple-500/30 to-pink-500/20"
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.formation.title} - {self.title}"

    class Meta:
        db_table = 'formation_feature'
        ordering = ['formation', 'order']


class FormationStat(models.Model):
    """Statistiques/Piliers d'une formation (experience pillars)"""
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='stats')
    label = models.CharField(max_length=100)  # "Guides prêts à l'emploi"
    value = models.CharField(max_length=50)  # "50+"
    detail = models.CharField(max_length=200)  # "templates, checklists et tunnels modifiables"
    color = models.CharField(max_length=100, null=True, blank=True)  # "from-purple-500 to-pink-500"
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.formation.title} - {self.label}"

    class Meta:
        db_table = 'formation_stat'
        ordering = ['formation', 'order']


class FormationStep(models.Model):
    """Étapes du roadmap/parcours type d'une formation"""
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='steps')
    title = models.CharField(max_length=200)  # "Jour 1-2 : positionnement clair + messages magnet"
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.formation.title} - Étape {self.order}"

    class Meta:
        db_table = 'formation_step'
        ordering = ['formation', 'order']


class Module(models.Model):
    """Module d'une formation"""
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    content = models.TextField()
    order = models.IntegerField()
    difficulty = models.CharField(max_length=50, null=True, blank=True)
    duration = models.CharField(max_length=50, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.formation.title} - {self.title}"

    class Meta:
        db_table = 'formation_module'
        ordering = ['formation', 'order']


class UserFormationProgress(models.Model):
    """Progression d'un utilisateur dans une formation"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='formation_progresses')
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='user_progresses')
    started_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    completed_modules = models.ManyToManyField(Module, through='CompletedModule', related_name='user_progresses')

    def __str__(self):
        return f"{self.user.username} - {self.formation.title}"

    class Meta:
        db_table = 'api_userformationprogress'
        unique_together = ['user', 'formation']


class CompletedModule(models.Model):
    """Table de liaison pour les modules complétés"""
    user_formation_progress = models.ForeignKey(UserFormationProgress, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE)

    class Meta:
        db_table = 'api_userformationprogress_completed_modules'
        unique_together = ['user_formation_progress', 'module']


class AIFinderCategory(models.Model):
    """Catégorie principale pour les outils IA"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, null=True, blank=True)
    color = models.CharField(max_length=7, null=True, blank=True)  # Hex color
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'iafinder_aifindercategory'
        verbose_name_plural = 'AIFinder Categories'
        ordering = ['order', 'name']


class AIFinderSubCategory(models.Model):
    """Sous-catégorie pour affiner le classement des outils IA"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, null=True, blank=True)
    color = models.CharField(max_length=7, null=True, blank=True)  # Hex color
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    categories = models.ManyToManyField(
        AIFinderCategory,
        through='AIFinderSubCategoryCategory',
        related_name='subcategories'
    )

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'iafinder_aifindersubcategory'
        verbose_name_plural = 'AIFinder SubCategories'
        ordering = ['order', 'name']


class AIFinderSubCategoryCategory(models.Model):
    """Table de liaison Many-to-Many entre sous-catégories et catégories"""
    subcategory = models.ForeignKey(AIFinderSubCategory, on_delete=models.CASCADE)
    category = models.ForeignKey(AIFinderCategory, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.subcategory.name} - {self.category.name}"

    class Meta:
        db_table = 'iafinder_aifindersubcategory_categories'
        unique_together = ['subcategory', 'category']


class AIFinderTool(models.Model):
    """Outil IA dans le catalogue"""
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField()
    content = models.TextField()
    url = models.URLField(max_length=200)
    logo = models.ImageField(
        upload_to='tools/logos/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif', 'svg']),
        ]
    )
    image = models.ImageField(
        upload_to='tools/images/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )
    video_url = models.URLField(max_length=200, null=True, blank=True)

    # Tarification
    plan = models.CharField(max_length=100)
    price = models.CharField(max_length=100)
    pricing_model = models.CharField(max_length=20)  # freemium, subscription, etc.
    promo = models.CharField(max_length=100, null=True, blank=True)

    # Statut
    status = models.CharField(max_length=20)  # active, beta, etc.
    verified = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    favorites_count = models.IntegerField(default=0)

    # SEO
    meta_title = models.CharField(max_length=200, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)
    tags = models.JSONField(default=list)

    # Nouveaux champs pour le frontend
    features = models.JSONField(default=list)  # Liste des fonctionnalités
    pros = models.JSONField(default=list)      # Points forts
    cons = models.JSONField(default=list)      # Points faibles
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0.0)
    users_count = models.CharField(max_length=20, null=True, blank=True)  # "15M+"
    note = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)  # Note éditoriale 0.0-5.0
    order = models.IntegerField(null=True, blank=True)  # Ordre d'affichage manuel

    # --- CMS (Alternatives preview Home) ---
    subtitle = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Sous-titre court (ex. \"Anthropic\", \"Europe\"). Fallback : 1re catégorie.",
    )
    ideal_for = models.CharField(
        max_length=200, blank=True, default="",
        help_text="Texte après \"Idéal :\" sur la carte preview alternatives.",
    )
    pill_label = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Libellé de la pill décorative (ex. \"Résumés propres\").",
    )
    ui_kind = models.CharField(
        max_length=10,
        choices=[
            ("lines", "Lignes"),
            ("kpi", "KPI (3 cartes)"),
            ("grid", "Grille 3 lignes"),
            ("img", "Image"),
            ("doc", "Document"),
            ("code", "Code"),
        ],
        blank=True, default="",
        help_text="Template visuel du mockup sur la carte preview alternatives. Vide → rotation auto.",
    )
    ui_kpi_labels = models.JSONField(
        default=list, blank=True,
        help_text='Si ui_kind=kpi : ex. [{"b":"+","span":"Sources"}, {"b":"✓","span":"Liens"}].',
    )

    # Relations
    main_categories = models.ManyToManyField(
        AIFinderCategory,
        through='AIFinderToolMainCategory',
        related_name='tools'
    )
    sub_categories = models.ManyToManyField(
        AIFinderSubCategory,
        through='AIFinderToolSubCategory',
        related_name='tools'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'iafinder_aifindertool'
        ordering = ['-favorites_count', 'name']  # Default; viewset overrides with order-aware sorting


class AIFinderToolMainCategory(models.Model):
    """Table de liaison Many-to-Many entre outils et catégories principales"""
    tool = models.ForeignKey(AIFinderTool, on_delete=models.CASCADE)
    category = models.ForeignKey(AIFinderCategory, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.tool.name} - {self.category.name}"

    class Meta:
        db_table = 'iafinder_aifindertool_main_categories'
        unique_together = ['tool', 'category']


class AIFinderToolSubCategory(models.Model):
    """Table de liaison Many-to-Many entre outils et sous-catégories"""
    tool = models.ForeignKey(AIFinderTool, on_delete=models.CASCADE)
    subcategory = models.ForeignKey(AIFinderSubCategory, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.tool.name} - {self.subcategory.name}"

    class Meta:
        db_table = 'iafinder_aifindertool_sub_categories'
        unique_together = ['tool', 'subcategory']


class AlternativesGPT(models.Model):
    """Groupe d'outils IA alternatifs (maximum 3 outils par groupe)"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    icon = models.CharField(max_length=10, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tools = models.ManyToManyField(
        AIFinderTool,
        through='AlternativesGPTTool',
        related_name='alternatives_groups'
    )

    def __str__(self):
        return self.title

    def clean(self):
        """Validation : maximum 3 outils par groupe"""
        from django.core.exceptions import ValidationError
        if self.pk:  # Si l'objet existe déjà
            current_count = self.tools.count()
            if current_count > 3:
                raise ValidationError(f'Un groupe AlternativesGPT ne peut contenir que 3 outils maximum. Actuellement: {current_count}')

    class Meta:
        db_table = 'alternativesgpt_alternativesgpt'
        ordering = ['title']


class AlternativesGPTTool(models.Model):
    """Table de liaison Many-to-Many entre AlternativesGPT et AIFinderTool"""
    alternatives_gpt = models.ForeignKey(AlternativesGPT, on_delete=models.CASCADE, related_name='tool_relations')
    tool = models.ForeignKey(AIFinderTool, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)  # Pour ordonner les outils dans le groupe

    def __str__(self):
        return f"{self.alternatives_gpt.title} - {self.tool.name}"

    def clean(self):
        """Validation : maximum 3 outils par groupe"""
        from django.core.exceptions import ValidationError
        if self.alternatives_gpt and self.alternatives_gpt.pk:
            # Compter les outils existants (exclure celui en cours de création/modification)
            existing_tools = AlternativesGPTTool.objects.filter(
                alternatives_gpt=self.alternatives_gpt
            ).exclude(pk=self.pk if self.pk else None)
            current_count = existing_tools.count()
            # Si on ajoute un nouvel outil (pas encore sauvegardé)
            if not self.pk and current_count >= 3:
                raise ValidationError('Un groupe AlternativesGPT ne peut contenir que 3 outils maximum.')
            # Note: Si on modifie un outil existant, on ne vérifie pas car on ne change pas le nombre total

    class Meta:
        db_table = 'alternativesgpt_alternativesgpt_tools'
        unique_together = ['alternatives_gpt', 'tool']
        ordering = ['alternatives_gpt', 'order']


class BlogCategory(models.Model):
    """Catégorie pour les articles de blog"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'blog_blogcategory'
        verbose_name_plural = 'Blog Categories'
        ordering = ['name']


class Blog(models.Model):
    """Article de blog"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    author = models.CharField(max_length=100)
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='blogs')
    short_description = models.TextField()
    image = models.ImageField(
        upload_to='blogs/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )
    published_date = models.DateTimeField(null=True, blank=True)
    content = models.TextField()
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Nouveaux champs pour le frontend
    read_time = models.CharField(max_length=20, null=True, blank=True)  # "5 min"
    featured = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'blog_blog'
        ordering = ['-published_date', '-created_at']


class Partenaire(models.Model):
    """Partenaire avec code de réduction et URL d'affiliation"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    image = models.ImageField(
        upload_to='partners/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif']),
        ]
    )
    short_description = models.TextField()
    tags = models.JSONField(default=list)  # Liste de tags
    discount_code = models.CharField(max_length=50, null=True, blank=True)
    affiliation_url = models.URLField(max_length=200)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Nouveaux champs pour le frontend
    color_gradient = models.CharField(max_length=100, null=True, blank=True)  # "from-green-500 to-emerald-500"
    logo = models.ImageField(
        upload_to='partners/logos/', null=True, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'avif', 'svg']),
        ]
    )
    discount_label = models.CharField(max_length=50, null=True, blank=True)  # "20% de réduction"

    # --- CMS additions ---
    badge_label = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Libellé du badge au-dessus du titre (fallback : discount_label).",
    )
    note = models.TextField(
        blank=True, default="",
        help_text="Note en bas de carte (ex. \"Offre susceptible d'évoluer…\").",
    )
    cta_label = models.CharField(
        max_length=100, blank=True, default="Profiter de l'offre",
    )
    cta_kind = models.CharField(
        max_length=16,
        choices=[
            ("link", "Lien interne"),
            ("anchor", "Ancre locale"),
            ("external", "Lien externe (nouvel onglet)"),
            ("stripe", "Achat Stripe"),
        ],
        default="external",
    )
    cta_url = models.CharField(
        max_length=500, blank=True, default="",
        help_text="Si vide et kind=external, retombera sur affiliation_url.",
    )
    cta_stripe_price_id = models.CharField(max_length=100, blank=True, default="")

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'partenaire_partenaire'
        ordering = ['title']


class SiteStatistics(models.Model):
    """Compteurs d'affichage du site (singleton) — valeurs saisies manuellement, pas des vrais compteurs"""
    tools_count = models.IntegerField(default=0, verbose_name="Nombre d'outils (affiché)")
    categories_count = models.IntegerField(default=0, verbose_name="Nombre de catégories (affiché)")
    subcategories_count = models.IntegerField(default=0, verbose_name="Nombre de sous-catégories (affiché)")
    users_count = models.IntegerField(default=0, verbose_name="Compteur utilisateurs (affiché)")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Statistiques du site (màj: {self.updated_at})"

    class Meta:
        db_table = 'api_sitestatistics'
        verbose_name = 'Site Statistics'
        verbose_name_plural = 'Site Statistics'

    def save(self, *args, **kwargs):
        """Assure qu'il n'y a qu'une seule instance (singleton)"""
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_instance(cls):
        """Récupère ou crée l'instance unique"""
        instance, _ = cls.objects.get_or_create(pk=1)
        return instance

    @classmethod
    def update_stats(cls):
        """
        Met à jour les statistiques réelles (outils, catégories, sous-catégories).
        users_count n'est pas recalculé : c'est une valeur affichée saisie manuellement dans l'admin.
        """
        instance = cls.get_instance()
        instance.tools_count = AIFinderTool.objects.filter(is_published=True).count()
        instance.categories_count = AIFinderCategory.objects.filter(is_active=True).count()
        instance.subcategories_count = AIFinderSubCategory.objects.filter(is_active=True).count()
        # users_count = valeur manuelle (admin), jamais écrasée ici
        instance.save()
        return instance
