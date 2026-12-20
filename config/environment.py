"""Environment parsing shared by Django and the deployment preflight."""
import os
import re
from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured


def value(name, default=""):
    return os.getenv(name, os.getenv("DJANGO_" + name, default)).strip()


def flag(name, default):
    raw = value(name, str(default)).lower()
    if raw in {"1", "true", "yes", "on"}:
        return True
    if raw in {"0", "false", "no", "off"}:
        return False
    raise ImproperlyConfigured(f"Set {name} to true or false.")


def hosts(render_host, production):
    default = "" if production else "localhost,127.0.0.1,[::1]"
    names = [h.strip().lower() for h in value("ALLOWED_HOSTS", default).split(",") if h.strip()]
    if render_host and render_host not in names:
        names.append(render_host)
    if not names or any(h != "[::1]" and not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", h) for h in names):
        raise ImproperlyConfigured("Set explicit ALLOWED_HOSTS without wildcards, schemes or ports.")
    origins = [s.strip() for s in value("CSRF_TRUSTED_ORIGINS").split(",") if s.strip()]
    if render_host and f"https://{render_host}" not in origins:
        origins.append(f"https://{render_host}")
    for origin in origins:
        if not re.fullmatch(r"https?://[a-zA-Z0-9][a-zA-Z0-9.-]*(?::[0-9]+)?", origin):
            raise ImproperlyConfigured("Supply explicit CSRF origins without paths or wildcards.")
        if production and not origin.startswith("https://"):
            raise ImproperlyConfigured("Production CSRF origins must use HTTPS.")
    return names, origins


def postgres(url, direct=False):
    name = "DIRECT_DATABASE_URL" if direct else "DATABASE_URL"
    try:
        parts = urlsplit(url)
        if (parts.scheme not in ("postgres", "postgresql") or not parts.hostname
                or not parts.username or not parts.password or not parts.path.strip("/") or parts.fragment):
            raise ValueError
        if direct and parts.hostname.split(".")[0].endswith("-pooler"):
            raise ValueError
        config = dj_database_url.parse(url, conn_max_age=0, disable_server_side_cursors=True)
    except (ValueError, TypeError):
        raise ImproperlyConfigured(f"Set {name} to a valid {'unpooled ' if direct else ''}PostgreSQL URL.") from None
    options = config.setdefault("OPTIONS", {})
    if options.get("sslmode") not in ("verify-ca", "verify-full"):
        options["sslmode"] = "require"
    options["prepare_threshold"] = None
    options.setdefault("connect_timeout", 10)
    return config


def database(base_dir, production, migrating):
    runtime = value("DATABASE_URL")
    direct = value("DIRECT_DATABASE_URL")
    if not production and not runtime and not direct:
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": base_dir / "db.sqlite3",
                "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 15}}
    normal = postgres(runtime)
    if direct or migrating:
        migration = postgres(direct, direct=True)
        host = normal["HOST"].split(".")
        host[0] = host[0].removesuffix("-pooler")
        if ".".join(host) != migration["HOST"] or normal["NAME"] != migration["NAME"]:
            raise ImproperlyConfigured("Both database URLs must target the same endpoint and database.")
        if migrating:
            return migration
    return normal
