import os
import mimetypes
from pathlib import Path
from dotenv import load_dotenv

# Charger .env automatiquement (dev local uniquement, ignore si absent)
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# =============================================================================
# Environment Detection
# =============================================================================

# Détecte si on est en production (Cloud Run injecte K_SERVICE / GOOGLE_CLOUD_PROJECT)
IS_PRODUCTION = (
    os.environ.get('K_SERVICE') is not None
    or os.environ.get('GOOGLE_CLOUD_PROJECT') is not None
    or os.environ.get('DJANGO_PRODUCTION', '').lower() in ('1', 'true', 'yes')
)

# =============================================================================
# Security Settings
# =============================================================================

# SECRET_KEY obligatoire en production. En dev, fallback explicite (jamais utilisé en prod).
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if IS_PRODUCTION:
        raise ValueError("DJANGO_SECRET_KEY est requis en production")
    SECRET_KEY = 'django-insecure-dev-only-key-not-for-production'

DEBUG = os.environ.get('DEBUG', '' if IS_PRODUCTION else 'True').lower() == 'true'

# Allowed hosts : configurable via la variable ALLOWED_HOSTS (séparée par virgules)
_allowed_hosts_env = os.environ.get('ALLOWED_HOSTS', '')
if _allowed_hosts_env:
    ALLOWED_HOSTS = [h.strip() for h in _allowed_hosts_env.split(',') if h.strip()]
elif IS_PRODUCTION:
    ALLOWED_HOSTS = []
else:
    ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Cloud Run injecte K_SERVICE — autoriser automatiquement le hostname du service
K_SERVICE = os.environ.get('K_SERVICE')
if K_SERVICE:
    ALLOWED_HOSTS.append(f'{K_SERVICE}.run.app')

# Domaine personnalisé optionnel
CUSTOM_DOMAIN = os.environ.get('CUSTOM_DOMAIN')
if CUSTOM_DOMAIN and CUSTOM_DOMAIN not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(CUSTOM_DOMAIN)

# Appels internes container (SSR Node → Django via localhost) en prod
if IS_PRODUCTION and '127.0.0.1' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('127.0.0.1')


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'corsheaders',
    'rest_framework',
    'storages',
    'axes',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'api',
    'cms',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'allauth.account.middleware.AccountMiddleware',
    'axes.middleware.AxesMiddleware',
    'api.middleware.GoogleTokenRefreshMiddleware',
    'api.middleware.ContentSecurityPolicyMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# =============================================================================
# CORS Configuration
# =============================================================================

# CORS configurable via env (séparé par virgules)
_cors_env = os.environ.get('CORS_ALLOWED_ORIGINS', '')
if _cors_env:
    CORS_ALLOWED_ORIGINS = [o.strip() for o in _cors_env.split(',') if o.strip()]
elif IS_PRODUCTION:
    CORS_ALLOWED_ORIGINS = []
else:
    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

# CSRF trusted origins (par défaut = mêmes que CORS)
_csrf_env = os.environ.get('CSRF_TRUSTED_ORIGINS', '')
if _csrf_env:
    CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_env.split(',') if o.strip()]
else:
    CSRF_TRUSTED_ORIGINS = list(CORS_ALLOWED_ORIGINS)

# Pattern regex optionnel pour matcher des sous-domaines dynamiques (ex: Cloud Run)
_cors_regex = os.environ.get('CORS_ALLOWED_ORIGIN_REGEXES', '')
if _cors_regex:
    CORS_ALLOWED_ORIGIN_REGEXES = [r.strip() for r in _cors_regex.split(',') if r.strip()]

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    'accept',
    'authorization',
    'content-type',
    'origin',
    'x-csrftoken',
    'x-device-fingerprint',
]

# =============================================================================
# Session & Cookie Configuration
# =============================================================================

SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 60 * 60 * 24 * 30  # 30 jours
SESSION_COOKIE_HTTPONLY = True
SESSION_SAVE_EVERY_REQUEST = True

if IS_PRODUCTION:
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SECURE_REDIRECT_EXEMPT = [r'^api/', r'^accounts/']
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
else:
    SESSION_COOKIE_SAMESITE = False
    CSRF_COOKIE_SAMESITE = False

CSRF_COOKIE_HTTPONLY = False  # Permet au JS de lire le token CSRF

ROOT_URLCONF = 'IAFinder.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'IAFinder.wsgi.application'

# =============================================================================
# Database Configuration
# =============================================================================

USE_POSTGRES = IS_PRODUCTION or os.environ.get('USE_POSTGRES', '').lower() in ('1', 'true', 'yes')

if USE_POSTGRES:
    _db_password = os.environ.get('DB_PASSWORD')
    if not _db_password and IS_PRODUCTION:
        raise ValueError("DB_PASSWORD est requis en production avec PostgreSQL")
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME', 'iafinder'),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': _db_password or '',
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 12}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# =============================================================================
# Static Files Configuration
# =============================================================================

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

AUTH_USER_MODEL = 'api.User'

SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'api.backends.EmailOrUsernameBackend',
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# django-axes : protection contre les attaques par force brute
AXES_FAILURE_LIMIT = 10
AXES_COOLOFF_TIME = 0.5  # 30 min lockout
AXES_LOCKOUT_PARAMETERS = [['username', 'ip_address']]
AXES_USERNAME_FORM_FIELD = 'email'
AXES_RESET_ON_SUCCESS = True

# django-allauth (auth sociale)
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*']
ACCOUNT_EMAIL_VERIFICATION = 'none'

SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_EMAIL_REQUIRED = True
SOCIALACCOUNT_EMAIL_VERIFICATION = 'none'
SOCIALACCOUNT_QUERY_EMAIL = True
SOCIALACCOUNT_ADAPTER = 'api.adapters.CustomSocialAccountAdapter'

# URL frontend (pour redirections OAuth, emails Stripe, etc.)
FRONTEND_URL = os.environ.get(
    'FRONTEND_URL',
    'http://localhost:5173' if not IS_PRODUCTION else ''
)

LOGIN_REDIRECT_URL = FRONTEND_URL or '/'
LOGOUT_REDIRECT_URL = FRONTEND_URL or '/'
ACCOUNT_LOGOUT_REDIRECT_URL = FRONTEND_URL or '/'
SOCIALACCOUNT_LOGIN_ON_GET = True

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {
            'access_type': 'offline',
        },
        'OAUTH_PKCE_ENABLED': True,
    },
}

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'api.axes_config.ApiFingerprintThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '500/hour',
        'user': '500/hour',
        'password_reset': '3/hour',
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =============================================================================
# Media Files Configuration
# =============================================================================

mimetypes.add_type('image/avif', '.avif')

try:
    import pillow_avif  # noqa: F401
except ImportError:
    pass

if IS_PRODUCTION:
    # Stockage Google Cloud Storage en production
    GS_BUCKET_NAME = os.environ.get('GS_BUCKET_NAME', '')
    GS_PROJECT_ID = os.environ.get('GS_PROJECT_ID', '')
    if not GS_BUCKET_NAME or not GS_PROJECT_ID:
        raise ValueError(
            "GS_BUCKET_NAME et GS_PROJECT_ID sont requis en production "
            "pour utiliser Google Cloud Storage"
        )
    GS_DEFAULT_ACL = 'publicRead'
    GS_QUERYSTRING_AUTH = False
    MEDIA_URL = f'https://storage.googleapis.com/{GS_BUCKET_NAME}/'

    STORAGES["default"] = {
        "BACKEND": "storages.backends.gcloud.GoogleCloudStorage",
        "OPTIONS": {
            "bucket_name": GS_BUCKET_NAME,
            "project_id": GS_PROJECT_ID,
        },
    }
else:
    MEDIA_URL = '/media/'
    MEDIA_ROOT = BASE_DIR / 'media'
    STORAGES["default"] = {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    }

# =============================================================================
# Third-party API keys
# =============================================================================

# xAI / Grok
XAI_API_KEY = os.environ.get('XAI_API_KEY', '')

# Stripe
STRIPE_API_KEY = os.environ.get('STRIPE_API_KEY', '')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', '')

# Stripe price IDs configurables via variables d'environnement
STRIPE_FREE_SUBSCRIPTION_PRICE_ID = os.environ.get('STRIPE_FREE_SUBSCRIPTION_PRICE_ID', '')
STRIPE_GUIDE_PRICE_ID = os.environ.get('STRIPE_GUIDE_PRICE_ID', '')
STRIPE_FORMATION_30_JOURS_PRICE_ID = os.environ.get('STRIPE_FORMATION_30_JOURS_PRICE_ID', '')

# Brevo (ex-Sendinblue) — service d'envoi d'emails transactionnels
BREVO_API_KEY = os.environ.get('BREVO_API_KEY', '')
BREVO_SENDER_NAME = os.environ.get('BREVO_SENDER_NAME', 'IA Finder')
BREVO_SENDER_EMAIL = os.environ.get('BREVO_SENDER_EMAIL', 'noreply@example.com')

# URL d'admin Django (configurable pour éviter le path /admin/ par défaut)
ADMIN_URL_PATH = os.environ.get('ADMIN_URL_PATH', 'admin')

# =============================================================================
# Logging Configuration (Production)
# =============================================================================

if IS_PRODUCTION:
    LOGGING = {
        'version': 1,
        'disable_existing_loggers': False,
        'handlers': {
            'console': {'class': 'logging.StreamHandler'},
        },
        'root': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'loggers': {
            'django': {
                'handlers': ['console'],
                'level': 'INFO',
                'propagate': False,
            },
        },
    }

# =============================================================================
# Cache Configuration
# =============================================================================

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}
