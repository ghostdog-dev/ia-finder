# IA Finder — Backend Django

Backend API REST pour une plateforme de découverte d'outils IA avec académie de formations intégrée et chatbot IA. Stack Django 6 + DRF + PostgreSQL.

## Aperçu

- **Catalogue d'outils IA** : 200+ outils classés par catégorie/sous-catégorie, recherche, favoris, alternatives
- **Académie de formations** : modules, progression, statistiques, roadmap
- **Paiements Stripe** : checkout authentifié + invité, webhook, abonnements
- **Chatbot IA** : intégration xAI/Grok avec function calling pour la recherche d'outils
- **Authentification** : email/username + Google OAuth (django-allauth), reset par code email
- **CMS intégré** : contenu pages (home, blog, formations, partenaires, alternatives)
- **Blog** : articles, catégories, FAQ
- **Partenaires** : codes promo, liens d'affiliation
- **Sécurité** : django-axes (anti brute-force), CSP headers, HSTS, rate limiting par fingerprint

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| Framework | Django 6.0 |
| API | Django REST Framework 3.15 |
| Auth sociale | django-allauth (Google OAuth) |
| Anti brute-force | django-axes |
| Base de données | PostgreSQL (prod) / SQLite (dev) |
| Stockage media | Google Cloud Storage (prod) / FileSystem (dev) |
| Serveur WSGI | Gunicorn + WhiteNoise |
| Paiements | Stripe |
| Emails | Brevo (ex-Sendinblue) |
| IA | xAI / Grok |
| Conteneurisation | Docker (Python 3.13-slim) |

## Installation

### Prérequis

- Python 3.11+
- (Optionnel) PostgreSQL 14+ pour le mode production-like
- (Optionnel) Compte Stripe, Brevo, xAI, Google Cloud pour les fonctionnalités complètes

### Démarrage rapide (SQLite, dev)

```bash
git clone <repo-url> && cd ia-finder
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Édite .env et définis au minimum DJANGO_SECRET_KEY

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

L'API est disponible sur `http://127.0.0.1:8000/api/`, l'admin sur `http://127.0.0.1:8000/admin/`.

### Mode PostgreSQL local

```bash
# Démarre Postgres (exemple Docker)
docker run -d --name iafinder-db -p 5432:5432 \
  -e POSTGRES_DB=iafinder -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres \
  postgres:16

# Dans .env :
USE_POSTGRES=true
DB_NAME=iafinder
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

python manage.py migrate
```

## Configuration

Toutes les variables d'environnement sont documentées dans [`.env.example`](.env.example).

### Variables obligatoires en production

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Clé secrète Django |
| `DB_PASSWORD` | Mot de passe PostgreSQL (si `USE_POSTGRES=true`) |
| `ALLOWED_HOSTS` | Hosts autorisés (séparés par virgules) |
| `CORS_ALLOWED_ORIGINS` | Origines CORS autorisées |
| `GS_BUCKET_NAME` + `GS_PROJECT_ID` | Bucket Google Cloud Storage pour les médias |

### Variables des intégrations

| Variable | Service |
|----------|---------|
| `STRIPE_API_KEY`, `STRIPE_WEBHOOK_SECRET` | Stripe (paiements) |
| `STRIPE_FREE_SUBSCRIPTION_PRICE_ID`, `STRIPE_GUIDE_PRICE_ID`, `STRIPE_FORMATION_30_JOURS_PRICE_ID` | IDs des produits Stripe |
| `BREVO_API_KEY`, `BREVO_SENDER_NAME`, `BREVO_SENDER_EMAIL`, `BREVO_CONTACT_LIST_ID` | Brevo (emails) |
| `XAI_API_KEY` | xAI/Grok (chatbot) |

## Structure du projet

```
ia-finder/
├── manage.py
├── Dockerfile
├── requirements.txt
├── .env.example
├── IAFinder/                # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── api/                     # App principale (utilisateurs, formations, outils IA, Stripe)
│   ├── models.py            # 15+ modèles
│   ├── views.py             # ViewSets DRF
│   ├── serializers.py
│   ├── urls.py
│   ├── admin.py
│   ├── permissions.py       # IsAdminOrReadOnly
│   ├── middleware.py        # Refresh token Google + CSP headers
│   ├── backends.py          # Auth email OU username
│   ├── adapters.py          # Adapter django-allauth
│   ├── stripe_views.py      # Checkout + webhook Stripe
│   ├── views_google_callback.py
│   ├── google_oauth.py
│   ├── axes_config.py       # Throttle DRF par fingerprint
│   ├── services/
│   │   ├── brevo_service.py # Emails Brevo
│   │   └── grok_service.py  # Chatbot xAI
│   ├── management/commands/ # Commandes Django custom
│   └── migrations/
└── cms/                     # CMS singleton (contenu pages)
    ├── models.py            # SiteGlobalContent, HomePageContent, etc.
    ├── views.py
    ├── serializers.py
    ├── urls.py
    └── migrations/
```

## Endpoints API

Base : `/api/`

### Authentification
- `POST /auth/register/` — Inscription
- `POST /auth/login/` — Connexion (email ou username)
- `POST /auth/logout/` — Déconnexion
- `GET  /auth/me/` — Profil de l'utilisateur courant
- `GET  /auth/csrf/` — Token CSRF
- `POST /auth/password-reset-request/` — Demande de reset par email
- `POST /auth/password-reset-confirm/` — Confirmation avec code reçu

### Outils IA
- `GET  /ai-tools/` — Liste des outils (paginée, filtrable, triable)
- `GET  /ai-tools/{slug}/` — Détail d'un outil
- `POST /ai-tools/{slug}/toggle_favorite/` — Ajouter/retirer des favoris
- `GET  /ai-categories/` — Catégories
- `GET  /ai-subcategories/` — Sous-catégories
- `GET  /alternatives-gpt/` — Groupes d'outils alternatifs

### Formations
- `GET  /formations/` — Catalogue
- `GET  /formations/{id}/` — Détail
- `GET  /modules/{id}/` — Contenu d'un module (si accès accordé)
- `POST /user-progress/` — S'inscrire à une formation
- `POST /user-progress/{id}/complete_module/` — Marquer un module comme terminé
- `GET  /my-formations/` — Formations de l'utilisateur

### Paiements Stripe
- `POST /stripe/create-checkout/` — Checkout (utilisateur connecté)
- `POST /stripe/guest-checkout/` — Checkout invité (compte créé via webhook)
- `POST /stripe/webhook/` — Webhook Stripe (CSRF exempt)

### Blog & Partenaires
- `GET /blog-categories/` / `GET /blogs/` / `GET /blogs/{slug}/`
- `GET /partenaires/` / `GET /partenaires/{slug}/`

### Chatbot
- `POST /chatbot/` — Conversation avec Grok (recherche d'outils par function calling)

### CMS (`/api/cms/`)
- `GET /cms/all/` — Tous les contenus CMS
- `GET /cms/home/`, `/cms/formation/`, `/cms/blog/`, `/cms/partners/`, `/cms/alternatives/`, `/cms/ia-finder/`, `/cms/globals/`

## Sécurité

- **Authentification** : sessions HTTP-only, cookies sécurisés en production
- **HTTPS forcé** en production avec HSTS preload (1 an)
- **Brute force** : django-axes (10 tentatives → 30 min lockout par couple email+IP)
- **Rate limiting** : 500/h par utilisateur + throttle dédié sur reset password (3/h)
- **CSP headers** : middleware custom
- **CSRF** : actif sur toutes les routes sauf webhook Stripe (signature Stripe vérifiée)
- **Mots de passe** : minimum 12 caractères, validation par 4 validators Django
- **Admin Django** : path configurable via `ADMIN_URL_PATH` pour éviter `/admin/` par défaut

## Déploiement

### Docker

```bash
docker build -t ia-finder-backend .
docker run -p 8080:8080 --env-file .env ia-finder-backend
```

### Google Cloud Run

L'app est conçue pour Cloud Run :
- Détection auto de la prod via `K_SERVICE` ou `GOOGLE_CLOUD_PROJECT`
- Connexion PostgreSQL via Cloud SQL Proxy (`DB_HOST=/cloudsql/...`)
- Stockage media via Google Cloud Storage
- HTTPS forcé avec HSTS

Configurer les variables via `gcloud run deploy --set-env-vars=...` ou un fichier YAML.

### Webhook Stripe

Configurer dans le dashboard Stripe → Webhooks → ajouter l'endpoint :
- URL : `https://ton-domaine.com/api/stripe/webhook/`
- Events : `checkout.session.completed`, `customer.subscription.*`, etc.
- Récupérer le signing secret → `STRIPE_WEBHOOK_SECRET`

### Google OAuth

1. Créer des credentials OAuth 2.0 dans Google Cloud Console
2. Ajouter l'URL de callback : `https://ton-domaine.com/accounts/google/login/callback/`
3. Créer une `SocialApp` dans l'admin Django avec les `client_id` et `client_secret`

## Commandes utiles

```bash
# Migrations
python manage.py makemigrations
python manage.py migrate

# Collect static (avant déploiement)
python manage.py collectstatic --noinput

# Shell Django
python manage.py shell

# Créer un superuser
python manage.py createsuperuser
```

## Licence

Ce code est mis à disposition à des fins de consultation et de démonstration uniquement. Toute copie, modification, redistribution ou réutilisation est interdite. Voir le fichier [LICENSE](LICENSE) pour plus de détails.
