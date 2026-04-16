from django.db.models import Prefetch
from django.views.decorators.cache import cache_page
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import Blog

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
from .serializers import (
    SiteGlobalContentSerializer,
    HomePageContentSerializer, HomeTestimonialSerializer, HomeGuideCardSerializer,
    HomeTrustLogoSerializer, HomeHowItWorksStepSerializer, HomeSponsorSerializer,
    HomeGuideBlogSerializer,
    FormationPageContentSerializer, FormationTargetAudienceSerializer,
    FormationTimelinePhaseSerializer, FormationTestimonialSerializer,
    FormationFAQSerializer, FormationWhatYouGetCardSerializer,
    BlogPageContentSerializer,
    PartnersPageContentSerializer,
    AlternativesPageContentSerializer,
    IAFinderPageContentSerializer,
)


def _build_globals_data():
    return SiteGlobalContentSerializer(SiteGlobalContent.load()).data


def _build_home_data():
    base = HomePageContent.load()
    page = HomePageContent.objects.prefetch_related(
        "hero_spotlight_tools",
        "ia_finder_preview_tools",
        "alternatives_preview_tools",
        "partners_preview_partners",
        Prefetch(
            "guides_featured_blogs",
            queryset=Blog.objects.filter(is_published=True).select_related("category"),
        ),
    ).get(pk=base.pk)
    return {
        **HomePageContentSerializer(page).data,
        "testimonials": HomeTestimonialSerializer(
            HomeTestimonial.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "guide_cards": HomeGuideCardSerializer(
            HomeGuideCard.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "guides_featured_blogs": HomeGuideBlogSerializer(
            page.guides_featured_blogs.all(),
            many=True,
        ).data,
        "trust_logos": HomeTrustLogoSerializer(
            HomeTrustLogo.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "how_it_works_steps": HomeHowItWorksStepSerializer(
            HomeHowItWorksStep.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "sponsors": HomeSponsorSerializer(
            HomeSponsor.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
    }


def _build_formation_data():
    page = FormationPageContent.load()
    return {
        **FormationPageContentSerializer(page).data,
        "target_audiences": FormationTargetAudienceSerializer(
            FormationTargetAudience.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "timeline_phases": FormationTimelinePhaseSerializer(
            FormationTimelinePhase.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "testimonials": FormationTestimonialSerializer(
            FormationTestimonial.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "faqs": FormationFAQSerializer(
            FormationFAQ.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
        "what_you_get_cards": FormationWhatYouGetCardSerializer(
            FormationWhatYouGetCard.objects.filter(is_active=True).order_by("order"), many=True
        ).data,
    }


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def globals_content(request):
    return Response(_build_globals_data())


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def home_content(request):
    return Response(_build_home_data())


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def formation_content(request):
    return Response(_build_formation_data())


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def blog_content(request):
    return Response(BlogPageContentSerializer(BlogPageContent.load()).data)


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def partners_content(request):
    return Response(PartnersPageContentSerializer(PartnersPageContent.load()).data)


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def alternatives_content(request):
    return Response(AlternativesPageContentSerializer(AlternativesPageContent.load()).data)


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def ia_finder_content(request):
    return Response(IAFinderPageContentSerializer(IAFinderPageContent.load()).data)


@cache_page(300)
@api_view(["GET"])
@permission_classes([AllowAny])
def cms_all(request):
    return Response({
        "globals": _build_globals_data(),
        "home": _build_home_data(),
        "formation": _build_formation_data(),
        "blog": BlogPageContentSerializer(BlogPageContent.load()).data,
        "partners": PartnersPageContentSerializer(PartnersPageContent.load()).data,
        "alternatives": AlternativesPageContentSerializer(AlternativesPageContent.load()).data,
        "ia_finder": IAFinderPageContentSerializer(IAFinderPageContent.load()).data,
    })
