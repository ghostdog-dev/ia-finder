from django.contrib import admin
from .models import (
    SiteGlobalContent,
    HomePageContent, HomeTestimonial, HomeGuideCard, HomeTrustLogo, HomeHowItWorksStep,
    HomeSponsor,
    FormationPageContent, FormationTargetAudience, FormationTimelinePhase,
    FormationTestimonial, FormationFAQ, FormationWhatYouGetCard,
    BlogPageContent,
    PartnersPageContent,
    AlternativesPageContent,
    IAFinderPageContent,
)


# =============================================================================
# Singleton Admin Base
# =============================================================================

class SingletonAdmin(admin.ModelAdmin):
    """Base admin for singleton models: no add (if exists), no delete."""

    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.load()
        from django.urls import reverse
        from django.shortcuts import redirect
        url = reverse(
            f"admin:{obj._meta.app_label}_{obj._meta.model_name}_change",
            args=[obj.pk],
        )
        return redirect(url)


# =============================================================================
# Global
# =============================================================================

@admin.register(SiteGlobalContent)
class SiteGlobalContentAdmin(SingletonAdmin):
    fieldsets = [
        ("Identité du site", {"fields": ("site_name", "site_tagline")}),
        ("Pied de page", {"fields": ("footer_description", "copyright_text", "disclaimer_text")}),
        ("Contact", {"fields": ("contact_email",)}),
    ]


# =============================================================================
# Home Page — CTA structurés + nouveaux champs
# =============================================================================

def _cta_fields(prefix):
    return (
        f"{prefix}_label",
        f"{prefix}_kind",
        f"{prefix}_url",
        f"{prefix}_stripe_price_id",
    )


@admin.register(HomePageContent)
class HomePageContentAdmin(SingletonAdmin):
    filter_horizontal = (
        "hero_spotlight_tools",
        "ia_finder_preview_tools",
        "alternatives_preview_tools",
        "partners_preview_partners",
        "guides_featured_blogs",
    )
    fieldsets = [
        ("Hero — Textes", {
            "fields": (
                "hero_eyebrow_text", "hero_badge_text",
                "hero_title", "hero_subtitle", "hero_paragraph",
                "hero_bullets", "hero_stats", "hero_note",
            ),
        }),
        ("Hero — CTA primaire (achat)", {"fields": _cta_fields("hero_cta_primary")}),
        ("Hero — CTA secondaire", {"fields": _cta_fields("hero_cta_secondary")}),
        ("Hero — Carte droite", {
            "fields": (
                "hero_right_card_title",
                "hero_right_card_chip_strong",
                "hero_right_card_side_label",
                "hero_right_card_subtitle",
                "hero_right_card_footer_left",
                "hero_right_card_description",
                "hero_spotlight_tools",
            ),
        }),
        ("Sponsors", {"fields": ("sponsors_label",)}),
        ("Comment ça marche", {
            "fields": (
                "how_it_works_title", "how_it_works_description",
                *_cta_fields("how_it_works_cta_primary"),
                *_cta_fields("how_it_works_cta_secondary"),
            ),
        }),
        ("Formation preview — Header", {
            "fields": (
                "formation_preview_title", "formation_preview_description",
                *_cta_fields("formation_preview_header_cta_primary"),
                *_cta_fields("formation_preview_header_cta_secondary"),
            ),
        }),
        ("Formation preview — Shell gauche", {
            "fields": (
                "formation_preview_kicker",
                "formation_preview_program_title",
                "formation_preview_program_description",
                "formation_preview_features",
                *_cta_fields("formation_preview_main_cta"),
                *_cta_fields("formation_preview_guide_cta"),
                "formation_preview_rating",
                "formation_preview_rating_label",
                "formation_preview_used_label",
            ),
        }),
        ("Formation preview — Offer card (droite)", {
            "fields": (
                "formation_preview_price",
                "formation_preview_original_price",
                "formation_preview_discount_label",
                "formation_preview_offer_sub",
                *_cta_fields("formation_preview_offer_cta"),
                "formation_preview_disclaimer",
            ),
        }),
        ("Formation preview — Calendrier", {
            "fields": (
                "formation_preview_calendar_title",
                "formation_preview_calendar_progress",
                "formation_preview_calendar_legend_done",
                "formation_preview_calendar_legend_next",
                "formation_preview_calendar_legend_todo",
                "formation_preview_mini_preview",
            ),
        }),
        ("IA Finder preview", {
            "fields": (
                "ia_finder_preview_title", "ia_finder_preview_description",
                "ia_finder_preview_footer_text",
                "ia_finder_preview_placeholder_text",
                "ia_finder_preview_card_cta_label",
                *_cta_fields("ia_finder_preview_header_cta_primary"),
                *_cta_fields("ia_finder_preview_header_cta_secondary"),
                "ia_finder_preview_tools",
            ),
        }),
        ("Alternatives preview", {
            "fields": (
                "alternatives_preview_title", "alternatives_preview_description",
                *_cta_fields("alternatives_preview_header_cta_primary"),
                *_cta_fields("alternatives_preview_header_cta_secondary"),
                "alternatives_preview_tools",
            ),
        }),
        ("Guides (blog home)", {
            "fields": (
                "guides_title", "guides_description", "guides_card_cta_label",
                *_cta_fields("guides_header_cta_primary"),
                *_cta_fields("guides_header_cta_secondary"),
                "guides_featured_blogs",
            ),
        }),
        ("Témoignages (avis)", {
            "fields": (
                "testimonials_title", "testimonials_description",
                *_cta_fields("testimonials_cta_primary"),
                *_cta_fields("testimonials_cta_secondary"),
            ),
        }),
        ("Partenaires preview", {
            "fields": (
                "partners_title", "partners_description",
                *_cta_fields("partners_header_cta_primary"),
                *_cta_fields("partners_header_cta_secondary"),
                "partners_preview_partners",
            ),
        }),
        ("CTA final", {
            "fields": (
                "final_cta_title", "final_cta_description",
                *_cta_fields("final_cta_primary"),
                *_cta_fields("final_cta_secondary"),
            ),
        }),
        ("SEO", {
            "fields": ("meta_title", "meta_description"),
            "classes": ("collapse",),
        }),
    ]


@admin.register(HomeTestimonial)
class HomeTestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "stars", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(HomeGuideCard)
class HomeGuideCardAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "cover_variant", "read_time", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)
    fieldsets = [
        ("Contenu", {
            "fields": ("category", "title", "description", "read_time"),
        }),
        ("Cover visuelle", {
            "fields": ("cover_variant", "cover_kpis"),
        }),
        ("CTA", {
            "fields": ("cta_label", "cta_kind", "cta_url", "cta_stripe_price_id"),
        }),
        ("Ordre & visibilité", {
            "fields": ("order", "is_active"),
        }),
        ("Legacy", {
            "fields": ("link",),
            "classes": ("collapse",),
        }),
    ]


@admin.register(HomeTrustLogo)
class HomeTrustLogoAdmin(admin.ModelAdmin):
    list_display = ("alt_text", "url", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(HomeSponsor)
class HomeSponsorAdmin(admin.ModelAdmin):
    list_display = ("name", "url", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)
    fields = ("name", "logo_light", "logo_dark", "url", "order", "is_active")


@admin.register(HomeHowItWorksStep)
class HomeHowItWorksStepAdmin(admin.ModelAdmin):
    list_display = ("title", "number_label", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)
    fields = ("title", "description", "number_label", "order", "is_active")


# =============================================================================
# Formation Page
# =============================================================================

@admin.register(FormationPageContent)
class FormationPageContentAdmin(SingletonAdmin):
    fieldsets = [
        ("Hero — Textes", {
            "fields": (
                "hero_title", "hero_title_highlight",
                "hero_subtitle", "hero_bullets",
                "hero_badge_text", "hero_user_stats", "hero_features_labels",
                "hero_offer_sub",
            ),
        }),
        ("Hero — CTA achat (Stripe)", {"fields": _cta_fields("hero_buy_cta")}),
        ("Hero — CTA Voir programme", {"fields": _cta_fields("hero_see_program_cta")}),
        ("Hero — CTA carte droite", {"fields": _cta_fields("hero_side_card_cta")}),
        ("Hero — Mini dashboard", {
            "fields": (
                "hero_dashboard_title",
                "hero_dashboard_subtitle",
                "hero_dashboard_progress_label",
                "hero_dashboard_progress_description",
                "hero_dashboard_progress_percent",
                "hero_dashboard_skills",
            ),
        }),
        ("Tarification (statics)", {
            "fields": ("price", "original_price", "discount_badge", "security_text"),
        }),
        ("Public cible", {"fields": ("target_title", "target_description")}),
        ("Programme", {
            "fields": (
                "program_title", "program_description",
                "program_phase_prefix", "program_default_pill_label",
                *_cta_fields("program_cta"),
            ),
        }),
        ("Témoignages (formation)", {
            "fields": ("testimonials_title", "testimonials_description"),
        }),
        ("Section tarifs", {
            "fields": (
                "pricing_title", "pricing_description",
                "pricing_kicker", "pricing_price_suffix", "pricing_old_meta",
                *_cta_fields("pricing_cta"),
                "pricing_cta_note",
                "pricing_gains_title", "pricing_avoids_title",
            ),
        }),
        ("Ce que vous obtenez", {
            "fields": (
                "what_you_get_title", "what_you_get_description",
                "what_you_get_gains", "what_you_get_avoids",
            ),
        }),
        ("FAQ", {"fields": ("faq_title", "faq_description")}),
        ("CTA final", {
            "fields": (
                "final_cta_title", "final_cta_description",
                *_cta_fields("final_cta"),
            ),
        }),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    ]


@admin.register(FormationTargetAudience)
class FormationTargetAudienceAdmin(admin.ModelAdmin):
    list_display = ("title", "icon_name", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(FormationTimelinePhase)
class FormationTimelinePhaseAdmin(admin.ModelAdmin):
    list_display = ("days", "title", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(FormationTestimonial)
class FormationTestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "stars", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(FormationFAQ)
class FormationFAQAdmin(admin.ModelAdmin):
    list_display = ("question_short", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)

    @admin.display(description="Question")
    def question_short(self, obj):
        return obj.question[:80] + ("..." if len(obj.question) > 80 else "")


@admin.register(FormationWhatYouGetCard)
class FormationWhatYouGetCardAdmin(admin.ModelAdmin):
    list_display = ("number", "title", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


# =============================================================================
# Other Pages
# =============================================================================

@admin.register(BlogPageContent)
class BlogPageContentAdmin(SingletonAdmin):
    fieldsets = [
        ("Contenu", {"fields": ("title", "description", "empty_state_text")}),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    ]


@admin.register(PartnersPageContent)
class PartnersPageContentAdmin(SingletonAdmin):
    fieldsets = [
        ("En-tête", {"fields": ("badge_text", "title", "description")}),
        ("Statistiques", {
            "fields": ("stats_partners_label", "stats_discount_label", "stats_users_label"),
        }),
        ("CTA bas de page", {
            "fields": ("bottom_cta_title", "bottom_cta_description", "bottom_cta_button_label"),
        }),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    ]


@admin.register(AlternativesPageContent)
class AlternativesPageContentAdmin(SingletonAdmin):
    fieldsets = [
        ("En-tête", {"fields": ("badge_text", "title", "description")}),
        ("CTA", {"fields": ("cta_title", "cta_description", "cta_button_label")}),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    ]


@admin.register(IAFinderPageContent)
class IAFinderPageContentAdmin(SingletonAdmin):
    fieldsets = [
        ("Contenu", {"fields": ("title", "description")}),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
    ]
