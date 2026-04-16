from rest_framework import serializers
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
# Helpers
# =============================================================================

def cta_payload(instance, prefix):
    """
    Extrait un CTA structuré depuis un modèle en utilisant le préfixe des 4 colonnes.
    Renvoie toujours les 4 clés (label, kind, url, stripe_price_id).
    """
    return {
        "label": getattr(instance, f"{prefix}_label", "") or "",
        "kind": getattr(instance, f"{prefix}_kind", "link") or "link",
        "url": getattr(instance, f"{prefix}_url", "") or "",
        "stripe_price_id": getattr(instance, f"{prefix}_stripe_price_id", "") or "",
    }


# =============================================================================
# Global
# =============================================================================

class SiteGlobalContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteGlobalContent
        exclude = ["id"]


# =============================================================================
# Home Page
# =============================================================================

# Liste des blocs CTA sur HomePageContent à aplatir en nested object.
_HOME_CTAS = [
    "hero_cta_primary",
    "hero_cta_secondary",
    "how_it_works_cta_primary",
    "how_it_works_cta_secondary",
    "formation_preview_header_cta_primary",
    "formation_preview_header_cta_secondary",
    "formation_preview_main_cta",
    "formation_preview_guide_cta",
    "formation_preview_offer_cta",
    "ia_finder_preview_header_cta_primary",
    "ia_finder_preview_header_cta_secondary",
    "alternatives_preview_header_cta_primary",
    "alternatives_preview_header_cta_secondary",
    "guides_header_cta_primary",
    "guides_header_cta_secondary",
    "testimonials_cta_primary",
    "testimonials_cta_secondary",
    "partners_header_cta_primary",
    "partners_header_cta_secondary",
    "final_cta_primary",
    "final_cta_secondary",
]


class HomePageContentSerializer(serializers.ModelSerializer):
    hero_spotlight_tool_ids = serializers.PrimaryKeyRelatedField(
        source="hero_spotlight_tools", many=True, read_only=True,
    )
    ia_finder_preview_tool_ids = serializers.PrimaryKeyRelatedField(
        source="ia_finder_preview_tools", many=True, read_only=True,
    )
    alternatives_preview_tool_ids = serializers.PrimaryKeyRelatedField(
        source="alternatives_preview_tools", many=True, read_only=True,
    )
    partners_preview_partner_ids = serializers.PrimaryKeyRelatedField(
        source="partners_preview_partners", many=True, read_only=True,
    )
    guides_featured_blog_ids = serializers.PrimaryKeyRelatedField(
        source="guides_featured_blogs", many=True, read_only=True,
    )
    ctas = serializers.SerializerMethodField()

    class Meta:
        model = HomePageContent
        exclude = (
            [
                "id",
                "hero_spotlight_tools",
                "ia_finder_preview_tools",
                "alternatives_preview_tools",
                "partners_preview_partners",
                "guides_featured_blogs",
                "hero_cta_primary_label_legacy",
                "hero_cta_secondary_label_legacy",
                "hero_user_badge",
                "hero_supporting_text",
                "trust_bar_label",
                "formation_preview_cta_label",
                "final_cta_button_label",
            ]
            + [f"{cta}_label" for cta in _HOME_CTAS]
            + [f"{cta}_kind" for cta in _HOME_CTAS]
            + [f"{cta}_url" for cta in _HOME_CTAS]
            + [f"{cta}_stripe_price_id" for cta in _HOME_CTAS]
        )

    def get_ctas(self, obj):
        return {cta: cta_payload(obj, cta) for cta in _HOME_CTAS}


class HomeGuideBlogSerializer(serializers.Serializer):
    """Minimaliste : juste ce dont la section Guides a besoin."""
    id = serializers.IntegerField()
    title = serializers.CharField()
    slug = serializers.SlugField()
    short_description = serializers.CharField()
    image = serializers.ImageField(allow_null=True, required=False)
    read_time = serializers.CharField(allow_null=True)
    category_name = serializers.SerializerMethodField()
    published_date = serializers.DateTimeField(allow_null=True)

    def get_category_name(self, obj):
        return obj.category.name if obj.category else ""


class HomeTestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeTestimonial
        fields = ["id", "name", "role", "quote", "stars", "order"]


class HomeGuideCardSerializer(serializers.ModelSerializer):
    cta = serializers.SerializerMethodField()

    class Meta:
        model = HomeGuideCard
        fields = [
            "id", "category", "title", "description", "read_time",
            "cover_variant", "cover_kpis", "cta", "order",
        ]

    def get_cta(self, obj):
        return cta_payload(obj, "cta")


class HomeTrustLogoSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeTrustLogo
        fields = ["id", "image", "alt_text", "url", "order"]


class HomeSponsorSerializer(serializers.ModelSerializer):
    logo_light = serializers.ImageField(allow_null=True, required=False)
    logo_dark = serializers.ImageField(allow_null=True, required=False)

    class Meta:
        model = HomeSponsor
        fields = ["id", "name", "logo_light", "logo_dark", "url", "order"]


class HomeHowItWorksStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeHowItWorksStep
        fields = ["id", "title", "description", "number_label", "order"]


# =============================================================================
# Formation Page
# =============================================================================

_FORMATION_CTAS = [
    "hero_buy_cta",
    "hero_see_program_cta",
    "hero_side_card_cta",
    "program_cta",
    "pricing_cta",
    "final_cta",
]


class FormationPageContentSerializer(serializers.ModelSerializer):
    ctas = serializers.SerializerMethodField()

    class Meta:
        model = FormationPageContent
        exclude = (
            ["id", "final_cta_button_label"]
            + [f"{cta}_label" for cta in _FORMATION_CTAS]
            + [f"{cta}_kind" for cta in _FORMATION_CTAS]
            + [f"{cta}_url" for cta in _FORMATION_CTAS]
            + [f"{cta}_stripe_price_id" for cta in _FORMATION_CTAS]
        )

    def get_ctas(self, obj):
        return {cta: cta_payload(obj, cta) for cta in _FORMATION_CTAS}


class FormationTargetAudienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormationTargetAudience
        fields = ["id", "icon_name", "title", "description", "order"]


class FormationTimelinePhaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormationTimelinePhase
        fields = [
            "id", "days", "color", "dot_color", "title", "description",
            "badges", "bullets", "link_label", "order",
        ]


class FormationTestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormationTestimonial
        fields = ["id", "name", "role", "quote", "stars", "order"]


class FormationFAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormationFAQ
        fields = ["id", "question", "answer", "order"]


class FormationWhatYouGetCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormationWhatYouGetCard
        fields = ["id", "number", "title", "description", "order"]


# =============================================================================
# Other Pages
# =============================================================================

class BlogPageContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogPageContent
        exclude = ["id"]


class PartnersPageContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PartnersPageContent
        exclude = ["id"]


class AlternativesPageContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlternativesPageContent
        exclude = ["id"]


class IAFinderPageContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = IAFinderPageContent
        exclude = ["id"]
