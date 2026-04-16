from rest_framework import serializers
from .models import (
    User, Formation, Module, UserFormationProgress, CompletedModule,
    FormationFeature, FormationStat, FormationStep,
    AIFinderCategory, AIFinderSubCategory, AIFinderTool,
    AlternativesGPT, AlternativesGPTTool, BlogCategory, Blog, Partenaire,
    SiteStatistics
)


class UserSerializer(serializers.ModelSerializer):
    """
    Champs sensibles en read_only pour empêcher élévation de privilèges
    et modification des achats / abonnements via l’API.
    """
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_active', 'is_superuser', 'stripe_customer_id',
            'date_joined', 'last_login',
            'active_subscription_price_ids', 'purchased_price_ids',
            'daily_requests_count', 'daily_tokens_used', 'daily_image_requests_count',
            'monthly_requests_count', 'monthly_tokens_used', 'monthly_image_requests_count',
            'last_daily_reset', 'last_monthly_reset',
            'purchased_tokens_remaining', 'purchased_images_remaining',
            'ai_favorites', 'formation_progress', 'profile_picture', 'default_collection_id'
        ]
        read_only_fields = [
            'id', 'date_joined', 'last_login',
            'is_active', 'is_superuser', 'stripe_customer_id',
            'active_subscription_price_ids', 'purchased_price_ids',
            'daily_requests_count', 'daily_tokens_used', 'daily_image_requests_count',
            'monthly_requests_count', 'monthly_tokens_used', 'monthly_image_requests_count',
            'last_daily_reset', 'last_monthly_reset',
            'purchased_tokens_remaining', 'purchased_images_remaining',
            'formation_progress',
        ]


class ModuleListSerializer(serializers.ModelSerializer):
    """Serializer public pour lister les modules (sans contenu)"""
    class Meta:
        model = Module
        fields = [
            'id', 'formation', 'title', 'order',
            'difficulty', 'duration', 'is_active'
        ]
        read_only_fields = ['id']


class ModuleDetailSerializer(serializers.ModelSerializer):
    """Serializer complet pour le détail d'un module (avec contenu - protégé)"""
    class Meta:
        model = Module
        fields = [
            'id', 'formation', 'title', 'content', 'order',
            'difficulty', 'duration', 'is_active'
        ]
        read_only_fields = ['id']


# Alias pour compatibilité
ModuleSerializer = ModuleDetailSerializer


class FormationFeatureSerializer(serializers.ModelSerializer):
    """Serializer pour les points forts d'une formation"""
    class Meta:
        model = FormationFeature
        fields = [
            'id', 'title', 'description', 'icon', 'accent_color', 'order', 'is_active'
        ]
        read_only_fields = ['id']


class FormationStatSerializer(serializers.ModelSerializer):
    """Serializer pour les statistiques d'une formation"""
    class Meta:
        model = FormationStat
        fields = [
            'id', 'label', 'value', 'detail', 'color', 'order', 'is_active'
        ]
        read_only_fields = ['id']


class FormationStepSerializer(serializers.ModelSerializer):
    """Serializer pour les étapes du roadmap d'une formation"""
    class Meta:
        model = FormationStep
        fields = [
            'id', 'title', 'order', 'is_active'
        ]
        read_only_fields = ['id']


class FormationSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Formation avec tous les éléments nested"""
    modules = ModuleListSerializer(many=True, read_only=True)  # Liste des modules sans contenu
    features = FormationFeatureSerializer(many=True, read_only=True)
    stats = FormationStatSerializer(many=True, read_only=True)
    steps = FormationStepSerializer(many=True, read_only=True)
    
    class Meta:
        model = Formation
        fields = [
            'id', 'title', 'description', 'icon', 'icon_emoji',
            'duration', 'is_active', 'stripe_price_id',
            # Instructeur
            'price', 'instructor', 'instructor_bio', 'instructor_image', 'instructor_title',
            'rating', 'students_count', 'image',
            # Sections de page
            'badge_text', 'features_title', 'features_subtitle',
            'experience_title', 'experience_subtitle', 'roadmap_title',
            'highlight_badges',
            # SEO
            'meta_title', 'meta_description',
            # Relations
            'modules', 'features', 'stats', 'steps',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'modules', 'features', 'stats', 'steps']


class CompletedModuleSerializer(serializers.ModelSerializer):
    """Serializer pour CompletedModule avec détails du module (SANS contenu)"""
    module = ModuleListSerializer(read_only=True)  # IMPORTANT: Utiliser ModuleListSerializer pour ne pas exposer le contenu
    module_id = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(),
        source='module',
        write_only=True
    )
    
    class Meta:
        model = CompletedModule
        fields = ['id', 'module', 'module_id']
        read_only_fields = ['id']


class UserFormationProgressSerializer(serializers.ModelSerializer):
    """Serializer pour UserFormationProgress avec modules complétés"""
    formation = FormationSerializer(read_only=True)
    formation_id = serializers.PrimaryKeyRelatedField(
        queryset=Formation.objects.all(),
        source='formation',
        write_only=True
    )
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='user',
        write_only=True,
        required=False
    )
    completed_modules = serializers.SerializerMethodField()

    def get_completed_modules(self, obj):
        """Accéder aux CompletedModule via la relation inverse (pas le M2M direct)"""
        completed = CompletedModule.objects.filter(
            user_formation_progress=obj
        ).select_related('module')
        return CompletedModuleSerializer(completed, many=True).data

    class Meta:
        model = UserFormationProgress
        fields = [
            'id', 'user', 'user_id', 'formation', 'formation_id',
            'started_at', 'last_activity', 'completed_modules'
        ]
        read_only_fields = ['id', 'started_at', 'last_activity']


class AIFinderCategorySerializer(serializers.ModelSerializer):
    """Serializer pour AIFinderCategory"""
    class Meta:
        model = AIFinderCategory
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'color',
            'order', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIFinderSubCategorySerializer(serializers.ModelSerializer):
    """Serializer pour AIFinderSubCategory avec catégories liées"""
    categories = AIFinderCategorySerializer(many=True, read_only=True)
    
    class Meta:
        model = AIFinderSubCategory
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'color',
            'order', 'is_active', 'categories', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'categories']


class AIFinderToolSerializer(serializers.ModelSerializer):
    """Serializer pour AIFinderTool avec catégories et sous-catégories"""
    main_categories = AIFinderCategorySerializer(many=True, read_only=True)
    sub_categories = AIFinderSubCategorySerializer(many=True, read_only=True)
    # Cast DecimalField → float côté API (sinon DRF sérialise en string et
    # le front plante sur .toFixed()).
    rating = serializers.FloatField()
    note = serializers.FloatField(allow_null=True, required=False)

    class Meta:
        model = AIFinderTool
        fields = [
            'id', 'name', 'slug', 'description', 'content', 'url',
            'logo', 'image', 'video_url',
            'plan', 'price', 'pricing_model', 'promo',
            'status', 'verified', 'is_published', 'favorites_count',
            'meta_title', 'meta_description', 'tags',
            'features', 'pros', 'cons', 'rating', 'users_count', 'note', 'order',
            'main_categories', 'sub_categories',
            # CMS additions
            'subtitle', 'ideal_for', 'pill_label', 'ui_kind', 'ui_kpi_labels',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'favorites_count',
            'main_categories', 'sub_categories'
        ]


class AlternativesGPTSerializer(serializers.ModelSerializer):
    """Serializer pour AlternativesGPT avec outils nested"""
    tools = AIFinderToolSerializer(many=True, read_only=True)
    
    class Meta:
        model = AlternativesGPT
        fields = [
            'id', 'title', 'slug', 'icon', 'is_active',
            'tools', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tools']
    
    def validate(self, data):
        """Validation : maximum 3 outils"""
        if 'tools' in self.initial_data:
            tools_count = len(self.initial_data.get('tools', []))
            if tools_count > 3:
                raise serializers.ValidationError(
                    'Un groupe AlternativesGPT ne peut contenir que 3 outils maximum.'
                )
        return data


class BlogCategorySerializer(serializers.ModelSerializer):
    """Serializer pour BlogCategory"""
    class Meta:
        model = BlogCategory
        fields = [
            'id', 'name', 'slug', 'description',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BlogSerializer(serializers.ModelSerializer):
    """Serializer pour Blog avec catégorie nested"""
    category = BlogCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=BlogCategory.objects.all(),
        source='category',
        write_only=True,
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = Blog
        fields = [
            'id', 'title', 'slug', 'author', 'category', 'category_id',
            'short_description', 'image', 'published_date', 'content',
            'is_published', 'read_time', 'featured', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PartenaireSerializer(serializers.ModelSerializer):
    """Serializer pour Partenaire (inclut CTA structuré)."""
    cta = serializers.SerializerMethodField()

    class Meta:
        model = Partenaire
        fields = [
            'id', 'title', 'slug', 'image', 'short_description',
            'tags', 'discount_code', 'affiliation_url', 'is_active',
            'color_gradient', 'logo', 'discount_label',
            # CMS additions
            'badge_label', 'note', 'cta',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_cta(self, obj):
        """CTA structuré. Si kind=external et url vide, retombe sur affiliation_url."""
        url = obj.cta_url or ""
        if obj.cta_kind == "external" and not url:
            url = obj.affiliation_url or ""
        return {
            "label": obj.cta_label or "Profiter de l'offre",
            "kind": obj.cta_kind or "external",
            "url": url,
            "stripe_price_id": obj.cta_stripe_price_id or "",
        }


class SiteStatisticsSerializer(serializers.ModelSerializer):
    """Serializer pour SiteStatistics"""
    class Meta:
        model = SiteStatistics
        fields = [
            'tools_count', 'categories_count', 'subcategories_count',
            'users_count', 'updated_at'
        ]
        read_only_fields = ['updated_at']


