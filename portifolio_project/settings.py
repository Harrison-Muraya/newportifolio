import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Private env file on the host (not in git). Used on PythonAnywhere for TEACH_TOKEN.
_SECRETS = BASE_DIR / ".pa_secrets.env"
if _SECRETS.is_file():
    for _line in _SECRETS.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if not _line or _line.startswith("#") or "=" not in _line:
            continue
        _key, _val = _line.split("=", 1)
        os.environ.setdefault(_key.strip(), _val.strip().strip('"').strip("'"))

def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


DEBUG = env_bool("DEBUG", True)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must be configured when DEBUG=False."
        )
    SECRET_KEY = "django-insecure-local-development-only"

allowed_hosts = os.environ.get("ALLOWED_HOSTS", "")
ALLOWED_HOSTS = [
    host.strip()
    for host in allowed_hosts.split(",")
    if host.strip()
] or ["127.0.0.1", "localhost", "harrisonmuraya.pythonanywhere.com"]

csrf_origins = os.environ.get("CSRF_TRUSTED_ORIGINS", "")
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in csrf_origins.split(",")
    if origin.strip()
]

# Server-only integrations. Values are never rendered into templates or JavaScript.
AGENT_CHAT_URL = os.environ.get("AGENT_CHAT_URL", "").strip() or (
    "http://127.0.0.1:2020/chat"
    if DEBUG
    else "http://197.248.201.233:2020/chat"
)
TEACH_TOKEN = os.environ.get("TEACH_TOKEN", "").strip()

DARAJA_ENVIRONMENT = os.environ.get("DARAJA_ENVIRONMENT", "sandbox").strip().lower()
DARAJA_CONSUMER_KEY = os.environ.get("DARAJA_CONSUMER_KEY", "").strip()
DARAJA_CONSUMER_SECRET = os.environ.get("DARAJA_CONSUMER_SECRET", "").strip()
DARAJA_SHORT_CODE = os.environ.get("DARAJA_SHORT_CODE", "").strip()
DARAJA_PASSKEY = os.environ.get("DARAJA_PASSKEY", "").strip()
DARAJA_CALLBACK_BASE_URL = os.environ.get("DARAJA_CALLBACK_BASE_URL", "").strip().rstrip("/")
DARAJA_CALLBACK_TOKEN = os.environ.get("DARAJA_CALLBACK_TOKEN", "").strip()
DARAJA_ACCOUNT_REFERENCE = os.environ.get(
    "DARAJA_ACCOUNT_REFERENCE",
    "Harrison Muraya",
)[:12]
DARAJA_TRANSACTION_DESCRIPTION = os.environ.get(
    "DARAJA_TRANSACTION_DESCRIPTION",
    "Portfolio payment demo",
)[:13]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'harrison.apps.HarrisonConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'portifolio_project.urls'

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
                'harrison.context_processors.agent',
            ],
        },
    },
]

WSGI_APPLICATION = 'portifolio_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'harrison' / 'static',
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
