from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from api.views_google_callback import google_callback_wrapper

urlpatterns = [
    # Path admin configurable via la variable d'environnement ADMIN_URL_PATH
    path(f'{settings.ADMIN_URL_PATH}/', admin.site.urls),
    # Callback Google personnalisé (intercepte l'IntegrityError AllAuth)
    path('accounts/google/login/callback/', google_callback_wrapper, name='google_callback_wrapper'),
    # django-allauth (Google, etc.)
    path('accounts/', include('allauth.urls')),
    path('api/', include('api.urls')),
    path('api/cms/', include('cms.urls')),
]

# Servir les fichiers media en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
