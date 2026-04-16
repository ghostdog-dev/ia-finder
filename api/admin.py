from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Formation, Module, UserFormationProgress, CompletedModule,
    FormationFeature, FormationStat, FormationStep,
    AIFinderCategory, AIFinderSubCategory, AIFinderSubCategoryCategory,
    AIFinderTool, AIFinderToolMainCategory, AIFinderToolSubCategory,
    AlternativesGPT, AlternativesGPTTool, BlogCategory, Blog, Partenaire,
    SiteStatistics
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin personnalisé pour le modèle User"""
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    readonly_fields = ['reset_code', 'reset_code_expires', 'last_daily_reset', 'last_monthly_reset']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Password Reset', {'fields': ('reset_code', 'reset_code_expires')}),
        ('Stripe & Subscriptions', {'fields': ('stripe_customer_id', 'active_subscription_price_ids', 'purchased_price_ids')}),
        ('Usage Limits', {'fields': (
            'daily_requests_count', 'daily_tokens_used', 'daily_image_requests_count',
            'monthly_requests_count', 'monthly_tokens_used', 'monthly_image_requests_count',
            'last_daily_reset', 'last_monthly_reset',
            'purchased_tokens_remaining', 'purchased_images_remaining'
        )}),
        ('Personalization', {'fields': ('ai_favorites', 'formation_progress', 'profile_picture', 'default_collection_id')}),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        """Rendre tous les champs optionnels dans le formulaire"""
        try:
            form = super().get_form(request, obj, **kwargs)
            # Rendre optionnels tous les champs JSONField et autres champs non-critiques
            optional_fields = [
                'stripe_customer_id', 'active_subscription_price_ids', 'purchased_price_ids',
                'ai_favorites', 'formation_progress', 'profile_picture', 'default_collection_id',
                'purchased_tokens_remaining', 'purchased_images_remaining'
            ]
            for field_name in optional_fields:
                if field_name in form.base_fields:
                    form.base_fields[field_name].required = False
            return form
        except Exception as e:
            # En cas d'erreur, retourner le formulaire par défaut
            return super().get_form(request, obj, **kwargs)


class ModuleInline(admin.TabularInline):
    """Inline pour afficher les modules dans Formation"""
    model = Module
    extra = 0
    fields = ['title', 'order', 'difficulty', 'duration', 'is_active']
    ordering = ['order']


class FormationFeatureInline(admin.TabularInline):
    """Inline pour les points forts (leviers) d'une formation"""
    model = FormationFeature
    extra = 0
    fields = ['title', 'description', 'icon', 'accent_color', 'order', 'is_active']
    ordering = ['order']


class FormationStatInline(admin.TabularInline):
    """Inline pour les statistiques (piliers) d'une formation"""
    model = FormationStat
    extra = 0
    fields = ['label', 'value', 'detail', 'color', 'order', 'is_active']
    ordering = ['order']


class FormationStepInline(admin.TabularInline):
    """Inline pour les étapes du roadmap d'une formation"""
    model = FormationStep
    extra = 0
    fields = ['title', 'order', 'is_active']
    ordering = ['order']


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    """Admin pour Formation avec gestion CMS complète"""
    list_display = ['title', 'icon_emoji', 'instructor', 'price', 'rating', 'students_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description', 'instructor']
    inlines = [ModuleInline, FormationFeatureInline, FormationStatInline, FormationStepInline]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'description', 'icon', 'icon_emoji', 'duration', 'image')
        }),
        ('Tarification', {
            'fields': ('price', 'stripe_price_id', 'is_active')
        }),
        ('Instructeur', {
            'fields': ('instructor', 'instructor_title', 'instructor_bio', 'instructor_image')
        }),
        ('Statistiques', {
            'fields': ('rating', 'students_count')
        }),
        ('Contenu de page (CMS)', {
            'fields': ('badge_text', 'features_title', 'features_subtitle', 
                      'experience_title', 'experience_subtitle', 'roadmap_title', 'highlight_badges'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(FormationFeature)
class FormationFeatureAdmin(admin.ModelAdmin):
    """Admin standalone pour les points forts"""
    list_display = ['title', 'formation', 'icon', 'order', 'is_active']
    list_filter = ['formation', 'is_active', 'icon']
    search_fields = ['title', 'description']
    ordering = ['formation', 'order']


@admin.register(FormationStat)
class FormationStatAdmin(admin.ModelAdmin):
    """Admin standalone pour les statistiques"""
    list_display = ['label', 'formation', 'value', 'order', 'is_active']
    list_filter = ['formation', 'is_active']
    search_fields = ['label', 'detail']
    ordering = ['formation', 'order']


@admin.register(FormationStep)
class FormationStepAdmin(admin.ModelAdmin):
    """Admin standalone pour les étapes"""
    list_display = ['title', 'formation', 'order', 'is_active']
    list_filter = ['formation', 'is_active']
    search_fields = ['title']
    ordering = ['formation', 'order']


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    """Admin pour Module"""
    list_display = ['title', 'formation', 'order', 'difficulty', 'duration', 'is_active']
    list_filter = ['formation', 'is_active', 'difficulty']
    search_fields = ['title', 'content']
    ordering = ['formation', 'order']
    readonly_fields = ['created_at', 'updated_at']


class CompletedModuleInline(admin.TabularInline):
    """Inline pour afficher les modules complétés"""
    model = CompletedModule
    extra = 0
    fields = ['module']
    readonly_fields = ['module']


@admin.register(UserFormationProgress)
class UserFormationProgressAdmin(admin.ModelAdmin):
    """Admin pour UserFormationProgress"""
    list_display = ['user', 'formation', 'started_at', 'last_activity']
    list_filter = ['formation', 'started_at']
    search_fields = ['user__username', 'formation__title']
    inlines = [CompletedModuleInline]
    readonly_fields = ['started_at', 'last_activity']


@admin.register(AIFinderCategory)
class AIFinderCategoryAdmin(admin.ModelAdmin):
    """Admin pour AIFinderCategory"""
    list_display = ['name', 'slug', 'icon', 'color', 'order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    ordering = ['order', 'name']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']


class AIFinderSubCategoryCategoryInline(admin.TabularInline):
    """Inline pour afficher les catégories liées"""
    model = AIFinderSubCategoryCategory
    extra = 0
    fields = ['category']


@admin.register(AIFinderSubCategory)
class AIFinderSubCategoryAdmin(admin.ModelAdmin):
    """Admin pour AIFinderSubCategory"""
    list_display = ['name', 'slug', 'get_categories', 'icon', 'color', 'order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    ordering = ['order', 'name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [AIFinderSubCategoryCategoryInline]
    readonly_fields = ['created_at', 'updated_at']
    
    def get_categories(self, obj):
        """Afficher les catégories principales dans la liste"""
        cats = obj.categories.all()[:3]
        if cats:
            return ", ".join([cat.name for cat in cats])
        return "-"
    get_categories.short_description = 'Catégories principales'




class AIFinderToolMainCategoryInline(admin.TabularInline):
    """Inline pour afficher les catégories principales"""
    model = AIFinderToolMainCategory
    extra = 1
    fields = ['category']
    verbose_name = 'Catégorie principale'
    verbose_name_plural = 'Catégories principales'


class AIFinderToolSubCategoryInline(admin.TabularInline):
    """Inline pour afficher les sous-catégories"""
    model = AIFinderToolSubCategory
    extra = 1
    fields = ['subcategory']
    verbose_name = 'Sous-catégorie'
    verbose_name_plural = 'Sous-catégories'


@admin.register(AIFinderTool)
class AIFinderToolAdmin(admin.ModelAdmin):
    """Admin pour AIFinderTool - Vue simplifiée avec tout au même endroit"""
    list_display = ['name', 'slug', 'get_main_categories', 'get_sub_categories', 'plan', 'price', 'rating', 'order', 'verified', 'is_published', 'favorites_count']
    list_editable = ['rating', 'order']
    list_filter = ['verified', 'is_published', 'status', 'pricing_model', 'plan']
    search_fields = ['name', 'description', 'content', 'tags']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [AIFinderToolMainCategoryInline, AIFinderToolSubCategoryInline]
    readonly_fields = ['created_at', 'updated_at', 'favorites_count']
    
    def get_main_categories(self, obj):
        """Afficher les catégories principales dans la liste"""
        cats = obj.main_categories.all()[:3]
        if cats:
            return ", ".join([cat.name for cat in cats])
        return "-"
    get_main_categories.short_description = 'Catégories principales'
    
    def get_sub_categories(self, obj):
        """Afficher les sous-catégories dans la liste"""
        subs = obj.sub_categories.all()[:3]
        if subs:
            return ", ".join([sub.name for sub in subs])
        return "-"
    get_sub_categories.short_description = 'Sous-catégories'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'slug', 'description', 'content', 'url')
        }),
        ('Médias', {
            'fields': ('logo', 'image', 'video_url')
        }),
        ('Tarification', {
            'fields': ('plan', 'price', 'pricing_model', 'promo')
        }),
        ('Statut', {
            'fields': ('status', 'verified', 'is_published', 'favorites_count', 'rating', 'note', 'order')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'tags')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def save_related(self, request, form, formsets, change):
        """Sauvegarde des relations M2M sans auto-synchronisation des sous-catégories"""
        super().save_related(request, form, formsets, change)


# Tables de liaison masquées - elles sont gérées automatiquement via les inlines
# dans AIFinderTool et AIFinderSubCategory


class AlternativesGPTToolInline(admin.TabularInline):
    """Inline pour afficher les outils dans AlternativesGPT"""
    model = AlternativesGPTTool
    extra = 0
    fields = ['tool', 'order']
    verbose_name = 'Outil'
    verbose_name_plural = 'Outils (maximum 3)'
    max_num = 3  # Limite à 3 outils


@admin.register(AlternativesGPT)
class AlternativesGPTAdmin(admin.ModelAdmin):
    """Admin pour AlternativesGPT avec validation de la limite"""
    list_display = ['title', 'slug', 'icon', 'get_tools_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [AlternativesGPTToolInline]
    readonly_fields = ['created_at', 'updated_at']
    
    def get_tools_count(self, obj):
        """Afficher le nombre d'outils dans la liste"""
        if obj.pk:
            count = obj.tools.count()
            return f"{count}/3"
        return "0/3"
    get_tools_count.short_description = 'Outils'
    
    def save_model(self, request, obj, form, change):
        """Sauvegarder avec validation de la limite"""
        super().save_model(request, obj, form, change)
        # La validation est gérée par la méthode clean() du modèle et max_num de l'inline
    
    def save_related(self, request, form, formsets, change):
        """Sauvegarder les relations avec validation"""
        try:
            # Sauvegarder d'abord l'objet principal et les inlines
            super().save_related(request, form, formsets, change)
            
            # Vérifier la limite après sauvegarde des inlines
            if form.instance.pk:
                tools_count = form.instance.tools.count()
                if tools_count > 3:
                    from django.contrib import messages
                    messages.warning(request, f'Attention : Ce groupe contient {tools_count} outils, mais la limite recommandée est de 3.')
        except Exception as e:
            # Ne pas bloquer la sauvegarde si la vérification échoue
            from django.contrib import messages
            messages.error(request, f'Erreur lors de la sauvegarde : {str(e)}')
            raise


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    """Admin pour BlogCategory"""
    list_display = ['name', 'slug', 'get_blogs_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    
    def get_blogs_count(self, obj):
        """Afficher le nombre d'articles dans la liste"""
        if obj.pk:
            return obj.blogs.count()
        return 0
    get_blogs_count.short_description = 'Articles'


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    """Admin pour Blog"""
    list_display = ['title', 'slug', 'author', 'category', 'is_published', 'published_date', 'created_at']
    list_filter = ['is_published', 'category', 'published_date', 'created_at']
    search_fields = ['title', 'author', 'short_description', 'content']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'slug', 'author', 'category')
        }),
        ('Contenu', {
            'fields': ('short_description', 'content', 'image')
        }),
        ('Publication', {
            'fields': ('is_published', 'published_date')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(SiteStatistics)
class SiteStatisticsAdmin(admin.ModelAdmin):
    """Admin pour les compteurs d'affichage du site (faux compteurs, saisie manuelle)"""
    list_display = ['__str__', 'tools_count', 'categories_count', 'subcategories_count', 'users_count', 'updated_at']
    readonly_fields = ['updated_at']
    fieldsets = (
        ('Compteurs affichés sur le site (saisie manuelle)', {
            'description': 'Ces valeurs sont affichées sur la page d\'accueil. Ce ne sont PAS des vrais compteurs automatiques.',
            'fields': ('tools_count', 'categories_count', 'subcategories_count', 'users_count')
        }),
        ('Métadonnées', {
            'fields': ('updated_at',)
        }),
    )

    def has_add_permission(self, request):
        return not SiteStatistics.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Partenaire)
class PartenaireAdmin(admin.ModelAdmin):
    """Admin pour Partenaire"""
    list_display = ['title', 'slug', 'discount_code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'short_description', 'discount_code', 'tags']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'slug', 'image', 'short_description')
        }),
        ('Affiliation', {
            'fields': ('discount_code', 'affiliation_url', 'tags')
        }),
        ('Statut', {
            'fields': ('is_active',)
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


