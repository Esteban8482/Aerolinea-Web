import environ
from django.core.exceptions import ImproperlyConfigured


def required(env, name):
    value = env(name)
    if not value.strip():
        raise ImproperlyConfigured(f"{name} no puede estar vacío.")
    return value


def database(env, variable="DATABASE_URL"):
    # Nunca aceptar SQLite ni convertir un error de configuración en otra base.
    config = environ.Env.db_url_config(required(env, variable))
    if config.get("ENGINE") != "django.db.backends.postgresql":
        raise ImproperlyConfigured(f"{variable} debe utilizar PostgreSQL.")
    if not all(config.get(key) for key in ("NAME", "USER", "PASSWORD", "HOST")):
        raise ImproperlyConfigured(f"{variable} requiere base, usuario, contraseña y host.")
    config.setdefault("OPTIONS", {})["connect_timeout"] = 3
    config["CONN_MAX_AGE"] = 0
    config["CONN_HEALTH_CHECKS"] = True
    return config


def public_https_url(value, *, origin=False):
    import ipaddress
    from urllib.parse import urlsplit

    parts = urlsplit(value)
    host = parts.hostname or ""
    invalid = (
        parts.scheme != "https"
        or not host
        or parts.username
        or parts.password
        or parts.query
        or parts.fragment
        or "*" in host
        or host == "localhost"
        or "." not in host
        or host.endswith((".localhost", ".local", ".internal"))
        or (origin and parts.path not in ("", "/"))
    )
    try:
        invalid = invalid or not ipaddress.ip_address(host).is_global
    except ValueError:
        pass
    if invalid:
        raise ImproperlyConfigured("Configure explicit public HTTPS frontend URLs and origins.")


def production_host(value):
    import re
    from urllib.parse import urlsplit

    if not re.fullmatch(r"[A-Za-z0-9.-]+", value) or value.startswith("."):
        raise ImproperlyConfigured(
            "Configure explicit production hostnames without URL or wildcard."
        )
    public_https_url("https://" + value, origin=True)
    return urlsplit("https://" + value).hostname
