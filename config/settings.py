import os
import secrets
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .environment import database, flag, hosts, value

BASE_DIR = Path(__file__).resolve().parent.parent
RENDER_HOST = value("RENDER_EXTERNAL_HOSTNAME").lower()
ON_RENDER = bool(RENDER_HOST or os.getenv("RENDER"))
REMOTE_DATABASE = bool(value("DATABASE_URL") or value("DIRECT_DATABASE_URL"))
DEBUG = flag("DEBUG", not (ON_RENDER or REMOTE_DATABASE))
if DEBUG and (ON_RENDER or REMOTE_DATABASE):
    raise ImproperlyConfigured("Disable DEBUG on Render and when using PostgreSQL.")
PRODUCTION = not DEBUG
SECRET_KEY = value("SECRET_KEY")
if PRODUCTION and len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("Provide a random SECRET_KEY of at least 50 characters.")
if not SECRET_KEY:
    key = BASE_DIR / ".local-key"
    if not key.exists():
        try:
            with open(os.open(key, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as file:
                file.write(secrets.token_urlsafe(64))
        except FileExistsError:
            pass
    SECRET_KEY = key.read_text().strip()
ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS = hosts(RENDER_HOST, PRODUCTION)
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "django.contrib.staticfiles", "accounts", "clients",
    "projects", "billing", "messaging", "notifications", "dashboard",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "accounts.access.context",
    ]},
}]
DATABASES = {"default": database(BASE_DIR, PRODUCTION, sys.argv[1:2] == ["migrate"])}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation." + name}
                            for name in ("UserAttributeSimilarityValidator", "MinimumLengthValidator",
                                         "CommonPasswordValidator", "NumericPasswordValidator")]
LANGUAGE_CODE = "en-gb"
FORMAT_MODULE_PATH = "config.formats"
TIME_ZONE = "Asia/Karachi"
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
WHITENOISE_AUTOREFRESH = not PRODUCTION
WHITENOISE_USE_FINDERS = not PRODUCTION
MEDIA_ROOT = BASE_DIR / "media"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": ("whitenoise.storage.CompressedManifestStaticFilesStorage" if PRODUCTION
                    else "whitenoise.storage.CompressedStaticFilesStorage")
    },
}
PROFILE_UPLOADS = not PRODUCTION
PASSWORD_RESET_ENABLED = True
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}

if PRODUCTION:
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 3600
    if ON_RENDER:
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
        SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"safe": {"()": "config.log.RequestFormatter"}},
        "handlers": {"stdout": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                                "formatter": "safe"}},
        "root": {"handlers": ["stdout"], "level": "INFO"},
        "loggers": {"django": {"handlers": ["stdout"], "level": "INFO", "propagate": False}},
    }
    # Never write password reset URLs to hosted logs.
    DEFAULT_FROM_EMAIL = value("DEFAULT_FROM_EMAIL")
    PASSWORD_RESET_ENABLED = bool(DEFAULT_FROM_EMAIL and value("SMTP_HOST")
                                  and value("SMTP_USER") and value("SMTP_PASSWORD"))
    MAILERS = {"default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {"host": value("SMTP_HOST"), "port": int(value("SMTP_PORT", "2525")),
                    "username": value("SMTP_USER"), "password": value("SMTP_PASSWORD"),
                    "use_tls": True, "timeout": 10},
    }}
    PROFILE_UPLOADS = bool(os.getenv("CLOUDINARY_URL"))
    STORAGES["default"] = {
        "BACKEND": "config.media.CloudinaryStorage" if PROFILE_UPLOADS else "config.media.DisabledStorage"
    }
    if PROFILE_UPLOADS:
        from importlib.util import find_spec

        if not find_spec("cloudinary"):
            raise ImproperlyConfigured("Install the optional Cloudinary dependency before enabling uploads.")
