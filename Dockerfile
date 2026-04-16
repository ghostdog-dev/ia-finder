# Dockerfile pour le backend Django IAFinder
# Utilise la dernière version stable Python pour la sécurité

FROM python:3.13-slim-bookworm

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Créer un utilisateur non-root pour la sécurité
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# Répertoire de travail
WORKDIR /app

# Installer les dépendances système nécessaires pour psycopg2 et Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    libwebp-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier et installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY . .

# Collecter les fichiers statiques
RUN python manage.py collectstatic --noinput

# Changer le propriétaire des fichiers
RUN chown -R appuser:appgroup /app

# Passer à l'utilisateur non-root
USER appuser

# Exposer le port
EXPOSE 8080

# Commande de démarrage avec gunicorn
CMD exec gunicorn --bind :$PORT --workers 2 --threads 4 --timeout 60 IAFinder.wsgi:application
