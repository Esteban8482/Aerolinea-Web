from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parents[2]
env = environ.Env()
DEBUG = False

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "apps.reference",
    "apps.users",
    "apps.wallets",
    "apps.flights",
    "apps.sales",
    "apps.communications",
    "apps.chatbot",
]

MIDDLEWARE = [
    "config.cache.PrivateApiCacheMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "apps.users.session_middleware.ApiSessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.users.session_middleware.IdleSessionMiddleware",
    "apps.users.root_access.RootAccessMiddleware",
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
ASGI_APPLICATION = "config.asgi.application"

AUTH_USER_MODEL = "users.User"
AUTHENTICATION_BACKENDS = ["apps.users.backends.AccountBackend"]
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
        "OPTIONS": {"user_attributes": ["username", "email", "root_id", "first_name", "last_name"]},
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
]

LANGUAGE_CODE = "es-co"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REGISTRATION_PRODUCTION = True
REGISTRATION_POLICY_REFERENCE = env("REGISTRATION_POLICY_REFERENCE", default="")
REGISTRATION_POLICY_VERSION = env("REGISTRATION_POLICY_VERSION", default="")
REGISTRATION_POLICY_URL = env("REGISTRATION_POLICY_URL", default="")
REGISTRATION_POLICY_APPROVED = env.bool("REGISTRATION_POLICY_APPROVED", default=False)
REGISTRATION_POLICY_IS_TEST = env.bool("REGISTRATION_POLICY_IS_TEST", default=True)
PRIVATE_MEDIA_ROOT = env("PRIVATE_MEDIA_ROOT", default=str(BASE_DIR / "private-media"))
REGISTRATION_TRUSTED_PROXIES = env.list("REGISTRATION_TRUSTED_PROXIES", default=[])
EMAIL_VERIFICATION_FRONTEND_URL = env("EMAIL_VERIFICATION_FRONTEND_URL", default="")

SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
# HU-008 comprueba actividad compartida; no renueva por polling ni en cada petición.
SESSION_COOKIE_AGE = 1800
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "COERCE_DECIMAL_TO_STRING": True,
    "EXCEPTION_HANDLER": "config.exceptions.api_exception_handler",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Aerolínea Web API",
    "DESCRIPTION": "Contrato OpenAPI de la API del sistema de tiquetes aéreos.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": False},
    "SWAGGER_UI_DIST": "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.32.9",
    "SWAGGER_UI_FAVICON_HREF": "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.32.9/favicon-32x32.png",
    "ENUM_NAME_OVERRIDES": {
        "CancellationStatusEnum": "apps.sales.models.CancellationResolution.Status",
        "HealthStatusEnum": ["ok", "unavailable"],
        "EstadoReservaEnum": "apps.sales.models.EstadoReserva",
        "EstadoCompraEnum": "apps.sales.models.EstadoCompra",
        "EstadoTiqueteEnum": "apps.sales.models.EstadoTiquete",
        "EstadoCheckinEnum": "apps.sales.models.EstadoCheckin",
        "EstadoVueloEnum": "apps.flights.models.EstadoVuelo",
        "TipoTrayectoEnum": "apps.sales.models.TipoTrayecto",
        "PaymentMethodKindEnum": "apps.wallets.models.PaymentMethod.Kind",
        "WalletMovementKindEnum": "apps.wallets.models.MovimientoBilletera.Tipo",
        "ConversationStatusEnum": "apps.communications.models.Conversation.Status",
    },
    "COMPONENT_SPLIT_REQUEST": True,
}

CSRF_FAILURE_VIEW = "config.exceptions.csrf_failure"
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"safe": {"()": "config.logging.SafeEventFormatter"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "safe"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "django.server": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

# API oficial fija; presupuesto total sin reintentos, incluido DNS.

PASSWORD_RECOVERY_FRONTEND_URL = env("PASSWORD_RECOVERY_FRONTEND_URL", default="")
AIRLINE_CODE_PREFIX = env("AIRLINE_CODE_PREFIX", default="XX")

# Passwordless check-in frontend; fragment carries the traveler-scoped credential.
GUEST_CHECKIN_FRONTEND_URL = env("GUEST_CHECKIN_FRONTEND_URL", default="")

CANCELLATION_FRONTEND_URL = env("CANCELLATION_FRONTEND_URL", default="")

PRIVATE_PROFILE_STORAGE = env("PRIVATE_PROFILE_STORAGE", default="filesystem")
if PRIVATE_PROFILE_STORAGE not in {"filesystem", "postgresql"}:
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("PRIVATE_PROFILE_STORAGE must be filesystem or postgresql.")
BOOTSTRAP_ROOT_ENABLED = env.bool("BOOTSTRAP_ROOT_ENABLED", default=False)
BOOTSTRAP_ROOT_ID = env("BOOTSTRAP_ROOT_ID", default="")
BOOTSTRAP_ROOT_EMAIL = env("BOOTSTRAP_ROOT_EMAIL", default="")
BOOTSTRAP_ROOT_PASSWORD = env("BOOTSTRAP_ROOT_PASSWORD", default="")

ACADEMIC_DEMO_MODE = env.bool("ACADEMIC_DEMO_MODE", default=False)
