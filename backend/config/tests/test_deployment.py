import os
import subprocess
import sys
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest
from django.core.files.base import ContentFile
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.users.images import PrivateProfileStorage
from apps.users.models import PrivateProfileImage, User
from config.settings.environment import public_https_url


def production_environment():
    return {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings.production",
        "DJANGO_SECRET_KEY": "synthetic-only-key-for-tests-0123456789-ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "DATABASE_URL": "postgresql://test:test@127.0.0.1:55439/test_deploy",
        "DJANGO_ALLOWED_HOSTS": "api.example.com",
        "DJANGO_CSRF_TRUSTED_ORIGINS": "https://web.example.com",
        "DJANGO_TRUST_PROXY": "true",
        "DJANGO_SECURE_HSTS_SECONDS": "3600",
        "EMAIL_BACKEND": "config.email_backends.brevo.BrevoEmailBackend",
        "BREVO_API_KEY": "synthetic",
        "BREVO_SENDER_NAME": "Alas",
        "BREVO_SENDER_EMAIL": "sender@example.com",
        "BREVO_REPLY_TO": "reply@example.com",
        "DEFAULT_FROM_EMAIL": "Alas <sender@example.com>",
        **{
            name: "https://web.example.com/page"
            for name in (
                "EMAIL_VERIFICATION_FRONTEND_URL",
                "PASSWORD_RECOVERY_FRONTEND_URL",
                "GUEST_CHECKIN_FRONTEND_URL",
                "CANCELLATION_FRONTEND_URL",
            )
        },
    }


def test_production_deploy_checks_without_smtp():
    result = subprocess.run(
        [sys.executable, "manage.py", "check", "--deploy"],
        cwd=Path(__file__).resolve().parents[2],
        env=production_environment(),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "name,value",
    [
        ("DJANGO_SECRET_KEY", "weak"),
        ("DJANGO_ALLOWED_HOSTS", "*"),
        ("DJANGO_CSRF_TRUSTED_ORIGINS", "http://example.com"),
        ("DATABASE_URL", "sqlite:///bad"),
        ("BREVO_API_KEY", ""),
        ("BREVO_SENDER_EMAIL", "bad"),
        ("PRIVATE_PROFILE_STORAGE", "unknown"),
        ("EMAIL_VERIFICATION_FRONTEND_URL", "https://127.0.0.1/page"),
    ],
)
def test_production_rejects_invalid_configuration(name, value):
    env = production_environment()
    env[name] = value
    result = subprocess.run(
        [sys.executable, "manage.py", "check"],
        cwd=Path(__file__).resolve().parents[2],
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


@pytest.mark.parametrize(
    "value",
    [
        "http://example.com",
        "https://localhost",
        "https://10.0.0.1",
        "https://web.example.com/#token",
        "https://user@example.com",
    ],
)
def test_private_or_insecure_frontend_urls(value):
    from django.core.exceptions import ImproperlyConfigured

    with pytest.raises(ImproperlyConfigured):
        public_https_url(value)


@pytest.mark.django_db
def test_database_profile_storage_persists_and_has_no_public_url(settings):
    settings.PRIVATE_PROFILE_STORAGE = "postgresql"
    storage = PrivateProfileStorage()
    name = storage.save("profiles/test.png", ContentFile(b"synthetic-image"))
    assert PrivateProfileStorage().open(name).read() == b"synthetic-image"
    assert storage.size(name) == 15
    with pytest.raises(ValueError):
        storage.url(name)
    storage.delete(name)
    assert not PrivateProfileImage.objects.filter(name=name).exists()


@pytest.mark.django_db
def test_database_avatar_endpoint_is_user_scoped(settings):
    settings.PRIVATE_PROFILE_STORAGE = "postgresql"
    owner = User.objects.create(
        email="owner@example.invalid", password="synthetic-test-password-2026"
    )
    other = User.objects.create(
        email="other@example.invalid", password="synthetic-test-password-2026"
    )
    owner.profile_image.save("owner.png", ContentFile(b"private-image"))
    client = APIClient()
    from django.urls import get_resolver, reverse

    # Endpoint URL is resolved from the existing named view.
    from apps.users.views import ProfileAvatarView

    route = next(
        p
        for p in get_resolver().url_patterns
        if getattr(p.callback, "view_class", None) is ProfileAvatarView
    )
    url = reverse(route.name)
    assert client.get(url).status_code in (401, 403)
    client.force_authenticate(other)
    assert client.get(url).status_code == 404
    client.force_authenticate(owner)
    response = client.get(url)
    assert response.content == b"private-image"
    assert response["Cache-Control"] == "private, no-store"


@pytest.mark.django_db(transaction=True)
def test_initialization_bootstrap_is_idempotent(settings):
    settings.BOOTSTRAP_ROOT_ENABLED = True
    settings.BOOTSTRAP_ROOT_ID = "synthetic-root"
    settings.BOOTSTRAP_ROOT_PASSWORD = "synthetic-long-password-for-root-2026"
    output = StringIO()
    with patch("apps.reference.management.commands.initialize_runtime.call_command"):
        call_command("initialize_runtime", stdout=output)
        root = User.objects.get(role=User.Role.ROOT)
        password = root.password
        settings.BOOTSTRAP_ROOT_PASSWORD = "must-not-overwrite"
        call_command("initialize_runtime", stdout=output)
    root.refresh_from_db()
    assert root.password == password
    assert not hasattr(root, "wallet")


@pytest.mark.django_db(transaction=True)
def test_task_scheduler_skips_overlapping_processor():
    from django.db import connection

    guard = connection.copy(alias="test_task_guard")
    try:
        with guard.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_lock(684274252)")
        with patch("apps.sales.management.commands.run_background_tasks.call_command") as task:
            call_command("run_background_tasks", once=True, stdout=StringIO())
        task.assert_not_called()
    finally:
        guard.close()


@pytest.mark.django_db(transaction=True)
def test_task_scheduler_refuses_pending_migrations():
    from django.core.management.base import CommandError

    with patch("apps.sales.management.commands.run_background_tasks.MigrationExecutor") as executor:
        executor.return_value.migration_plan.return_value = [object()]
        with pytest.raises(CommandError, match="migrations pending"):
            call_command("run_background_tasks", once=True)
