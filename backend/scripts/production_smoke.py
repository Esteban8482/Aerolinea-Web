"""CI-only Docker startup check with synthetic settings and isolated CI PostgreSQL."""

import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen
from uuid import uuid4


def run(*args):
    return subprocess.run(args, check=True)


def main():
    root = Path(__file__).resolve().parents[2]
    config = {}
    for line in (root / ".env.production.example").read_text().splitlines():
        if line and not line.startswith("#"):
            key, value = line.split("=", 1)
            config[key] = value
    config.update(
        DJANGO_SECRET_KEY="synthetic-only-ci-secret-0123456789-ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        DATABASE_URL="postgresql://aerolinea:ci-only-password@127.0.0.1:5432/test_aerolinea",
        DJANGO_ALLOWED_HOSTS="api.example.com",
        DJANGO_CSRF_TRUSTED_ORIGINS="https://web.example.com",
        BREVO_API_KEY="synthetic-not-a-provider-key",
        PORT="18080",
    )
    for key in config:
        if key.endswith("FRONTEND_URL"):
            config[key] = "https://web.example.com/page"
    name = "alas-ci-" + uuid4().hex
    environment = [item for key, value in config.items() for item in ("-e", f"{key}={value}")]
    base = ["docker", "run", "--rm", "--network", "host", *environment]
    try:
        run(*base, "--name", name, "-d", "alas-production")
        for attempt in range(120):
            try:
                request = Request(
                    "http://127.0.0.1:18080/api/health/",
                    headers={"Host": "api.example.com", "X-Forwarded-Proto": "https"},
                )
                with urlopen(request, timeout=3) as response:
                    assert response.status == 200
                break
            except OSError:
                if attempt == 119:
                    raise RuntimeError("Production health readiness timeout") from None
                time.sleep(1)
        run(*base, "alas-production", "python", "manage.py", "initialize_runtime")
        run(*base, "alas-production", "python", "manage.py", "run_background_tasks", "--once")
    finally:
        subprocess.run(["docker", "logs", name], check=False)
        subprocess.run(["docker", "rm", "-f", name], check=False)


if __name__ == "__main__":
    main()
