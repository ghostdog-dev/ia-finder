from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, FormationViewSet, ModuleViewSet,
    UserFormationProgressViewSet,
    AIFinderCategoryViewSet, AIFinderSubCategoryViewSet, AIFinderToolViewSet,
    AlternativesGPTViewSet, BlogCategoryViewSet, BlogViewSet, PartenaireViewSet,
    site_statistics, my_formations,
    auth_login, auth_logout, auth_register, auth_me, get_csrf_token,
    google_token_status, google_token_refresh,
    chatbot_assistant,
    password_reset_request, password_reset_confirm,
)
from .stripe_views import (
    create_checkout_session, create_guest_checkout_session, stripe_webhook,
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'formations', FormationViewSet, basename='formation')
router.register(r'modules', ModuleViewSet, basename='module')
router.register(r'user-progress', UserFormationProgressViewSet, basename='user-formation-progress')

# AI Finder - routes avec alias pour compatibilité frontend
router.register(r'ai-categories', AIFinderCategoryViewSet, basename='ai-category')
router.register(r'categories', AIFinderCategoryViewSet, basename='category')  # Alias
router.register(r'ai-subcategories', AIFinderSubCategoryViewSet, basename='ai-subcategory')
router.register(r'subcategories', AIFinderSubCategoryViewSet, basename='subcategory')  # Alias
router.register(r'ai-tools', AIFinderToolViewSet, basename='ai-tool')
router.register(r'tools', AIFinderToolViewSet, basename='tool')  # Alias

# Alternatives GPT
router.register(r'alternatives-gpt', AlternativesGPTViewSet, basename='alternatives-gpt')
router.register(r'alternatives', AlternativesGPTViewSet, basename='alternative')  # Alias

# Blog
router.register(r'blog-categories', BlogCategoryViewSet, basename='blog-category')
router.register(r'blogs', BlogViewSet, basename='blog')

# Partenaires
router.register(r'partenaires', PartenaireViewSet, basename='partenaire')
router.register(r'partners', PartenaireViewSet, basename='partner')  # Alias

urlpatterns = [
    path('', include(router.urls)),
    path('stats/', site_statistics, name='site-statistics'),
    # Authentication endpoints
    path('auth/login/', auth_login, name='auth-login'),
    path('auth/logout/', auth_logout, name='auth-logout'),
    path('auth/register/', auth_register, name='auth-register'),
    path('auth/me/', auth_me, name='auth-me'),
    path('auth/csrf/', get_csrf_token, name='auth-csrf'),
    # Google OAuth token management
    path('auth/google/token-status/', google_token_status, name='google-token-status'),
    path('auth/google/token-refresh/', google_token_refresh, name='google-token-refresh'),
    # User-specific endpoints
    path('my-formations/', my_formations, name='my-formations'),
    # Chatbot endpoint
    path('chatbot/', chatbot_assistant, name='chatbot-assistant'),
    # Password reset endpoints
    path('auth/password-reset-request/', password_reset_request, name='password-reset-request'),
    path('auth/password-reset-confirm/', password_reset_confirm, name='password-reset-confirm'),
    # Stripe payment endpoints
    path('stripe/create-checkout/', create_checkout_session, name='stripe-create-checkout'),
    path('stripe/guest-checkout/', create_guest_checkout_session, name='stripe-guest-checkout'),
    path('stripe/webhook/', stripe_webhook, name='stripe-webhook'),
]
