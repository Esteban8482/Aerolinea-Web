from .base import *  # noqa: F403
from .environment import database, required

env.read_env(BASE_DIR.parent / ".env")
EMAIL_VERIFICATION_FRONTEND_URL = env("EMAIL_VERIFICATION_FRONTEND_URL", default="")
REGISTRATION_PRODUCTION = False
REGISTRATION_POLICY_REFERENCE = env("REGISTRATION_POLICY_REFERENCE", default="LEY-1581-2012")
REGISTRATION_POLICY_VERSION = env("REGISTRATION_POLICY_VERSION", default="1.0")
REGISTRATION_POLICY_URL = env(
    "REGISTRATION_POLICY_URL",
    default="http://localhost:8000/api/v1/auth/registration-policy/document/",
)
# La política activa no implica aprobación legal externa.
REGISTRATION_POLICY_APPROVED = False
REGISTRATION_POLICY_IS_TEST = False
PRIVATE_MEDIA_ROOT = env("PRIVATE_MEDIA_ROOT", default=str(BASE_DIR / "private-media"))
REGISTRATION_TRUSTED_PROXIES = env.list("REGISTRATION_TRUSTED_PROXIES", default=[])
SECRET_KEY = required(env, "DJANGO_SECRET_KEY")
DATABASES = {"default": database(env)}
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])
DEBUG = env.bool("DJANGO_DEBUG", default=True)
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
EMAIL_BACKEND = env("EMAIL_BACKEND", default="") or "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_TIMEOUT = 10
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="") or "no-reply@example.invalid"
API_DOCUMENTATION_ENABLED = True

PASSWORD_RECOVERY_FRONTEND_URL = env("PASSWORD_RECOVERY_FRONTEND_URL", default="")
