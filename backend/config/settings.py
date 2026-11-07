"""
Réglages Django de JokkoCité.

Toutes les valeurs sensibles ou propres à l'environnement viennent des
variables d'environnement (fichier .env en local, tableau de bord Render en ligne).
"""

import os
import sys
from datetime import timedelta
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
# Le fichier .env du projet l'emporte sur les variables Windows/macOS du même nom (ex. une vieille LLM_API_KEY).
# En ligne (Render), il n'y a pas de fichier .env : seules les variables du service comptent.
load_dotenv(BASE_DIR / ".env", override=True)

# Les tests n'appellent jamais la vraie IA (lent, payant, dépend du réseau) : ils la simulent.
if len(sys.argv) > 1 and sys.argv[1] == "test":
    os.environ["LLM_API_KEY"] = ""
    os.environ["GEMINI_API_KEY"] = ""


def env_bool(name, default=False):
    return os.getenv(name, str(default)).lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


DEBUG = env_bool("DEBUG", True)

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError("SECRET_KEY doit être défini en production.")
    SECRET_KEY = "dev-insecure-key-only-for-local-development-0123456789"

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")
# Render fournit automatiquement l'adresse du service (ex. jokkocite-api.onrender.com).
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])

# Mode démo : le code SMS est toujours 123456, aucun SMS réel n'est envoyé.
DEMO_MODE = env_bool("DEMO_MODE", True)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Bibliothèques
    "rest_framework",
    "corsheaders",
    "django_filters",
    # Applications JokkoCité
    "communes",
    "accounts",
    "reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Base de données : PostgreSQL si DATABASE_URL est défini, sinon SQLite en local.
DATABASES = {
    "default": dj_database_url.parse(
        os.getenv("DATABASE_URL") or f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 6}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Dakar"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

def clean_cloudinary_url(raw):
    """
    Tolère les erreurs de copier-coller les plus courantes dans Render :
    « CLOUDINARY_URL=cloudinary://… », guillemets, espaces ou retour à la ligne.
    """
    value = (raw or "").strip().strip("\"'").strip()
    if value.upper().startswith("CLOUDINARY_URL="):
        value = value.split("=", 1)[1].strip().strip("\"'").strip()
    return value


# Photos : Cloudinary si CLOUDINARY_URL est défini, sinon le disque local.
CLOUDINARY_URL = clean_cloudinary_url(os.getenv("CLOUDINARY_URL"))
USE_CLOUDINARY = bool(CLOUDINARY_URL)
if USE_CLOUDINARY:
    if not CLOUDINARY_URL.startswith("cloudinary://"):
        # Mieux vaut un déploiement refusé (Render garde l'ancienne version) qu'un site en erreur 500.
        raise RuntimeError(
            "CLOUDINARY_URL invalide : la valeur doit commencer par « cloudinary:// » "
            "(copiez la « API environment variable » du tableau de bord Cloudinary)."
        )
    if "<" in CLOUDINARY_URL or ">" in CLOUDINARY_URL:
        # Le tableau de bord Cloudinary affiche « <your_api_key>:<your_api_secret> » tant qu'on ne révèle pas la clé.
        raise RuntimeError(
            "CLOUDINARY_URL contient encore « <your_api_key> » ou « <your_api_secret> » : "
            "remplacez-les par la vraie clé et le vrai secret (page API Keys de Cloudinary)."
        )
    # Le SDK Cloudinary lit cette variable : on lui donne la version nettoyée.
    os.environ["CLOUDINARY_URL"] = CLOUDINARY_URL
STORAGES = {
    "default": {
        "BACKEND": "config.cloudinary_storage.CloudinaryMediaStorage"
        if USE_CLOUDINARY
        else "django.core.files.storage.FileSystemStorage",
    },
    # Fichiers de l'admin Django, compressés et servis par WhiteNoise.
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG
        else "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# API
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "EXCEPTION_HANDLER": "config.exceptions.api_exception_handler",
    "DEFAULT_THROTTLE_RATES": {
        # 5 signalements par heure et par utilisateur (règle anti-spam)
        "reports_create": os.getenv("REPORTS_RATE", "5/hour"),
        # Suggestions de l'IA à partir d'une photo (chaque photo essayée en compte une)
        "reports_suggest": os.getenv("SUGGEST_RATE", "30/hour"),
        # Inscription / connexion / code SMS, par adresse IP (large : une salle de démo partage le même wifi)
        "auth": os.getenv("AUTH_RATE", "60/hour"),
    },
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=2),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
}

CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
# Facultatif : accepter aussi les adresses de prévisualisation Vercel, ex. ^https://jokkocite-.*\.vercel\.app$
CORS_ALLOWED_ORIGIN_REGEXES = env_list("CORS_ALLOWED_ORIGIN_REGEXES")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")

# Sécurité en production (Render termine le HTTPS devant Django)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_CONTENT_TYPE_NOSNIFF = True
    # Les URL /api/health sont appelées sans slash final : pas de redirection HTTPS pour la sonde de Render.
    SECURE_REDIRECT_EXEMPT = [r"^api/health$"]

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO" if not DEBUG else "WARNING"},
    # Les refus normaux (400, 401, 403, 429) ne sont pas des erreurs : on ne journalise que les 500.
    "loggers": {"django.request": {"level": "ERROR"}},
}

# Zone de la commune : les coordonnées d'un signalement doivent tomber dedans.
# Par défaut, un rectangle qui couvre toute la région de Dakar avec une marge
# (Rufisque, Diamniadio, Sébikotane, Bambilor compris).
COMMUNE_BBOX = {
    "min_lat": float(os.getenv("COMMUNE_MIN_LAT", "14.45")),
    "max_lat": float(os.getenv("COMMUNE_MAX_LAT", "14.95")),
    "min_lng": float(os.getenv("COMMUNE_MIN_LNG", "-17.60")),
    "max_lng": float(os.getenv("COMMUNE_MAX_LNG", "-16.95")),
}
