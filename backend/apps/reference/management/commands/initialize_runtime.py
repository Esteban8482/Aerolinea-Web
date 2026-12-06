import time
from contextlib import contextmanager

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError, connection


@contextmanager
def runtime_lock():
    # Session lock spans the non-atomic migrate command and catalogue transactions.
    with connection.cursor() as cursor:
        cursor.execute("SET lock_timeout = '60s'")
        cursor.execute("SELECT pg_advisory_lock(684274251)")
    try:
        yield
    finally:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_unlock(684274251)")
            cursor.execute("SET lock_timeout = '0'")


class Command(BaseCommand):
    help = "Idempotent PostgreSQL migrations and required reference catalogues."

    def handle(self, *args, **options):
        for attempt in range(10):
            try:
                connection.ensure_connection()
                break
            except OperationalError:
                connection.close()
                if attempt == 9:
                    raise CommandError("PostgreSQL readiness timeout.") from None
                time.sleep(2)
        with runtime_lock():
            call_command("migrate", interactive=False)
            call_command("load_reference_catalogues", if_needed=True)
            if settings.BOOTSTRAP_ROOT_ENABLED:
                from apps.users.models import User
                from apps.users.services import provision_root

                if not User.objects.filter(role=User.Role.ROOT).exists():
                    if not settings.BOOTSTRAP_ROOT_ID or not settings.BOOTSTRAP_ROOT_PASSWORD:
                        raise CommandError("ROOT bootstrap requires explicit credentials.")
                    try:
                        provision_root(
                            root_id=settings.BOOTSTRAP_ROOT_ID,
                            password=settings.BOOTSTRAP_ROOT_PASSWORD,
                            email=settings.BOOTSTRAP_ROOT_EMAIL or None,
                        )
                    except Exception:
                        raise CommandError("ROOT bootstrap validation failed.") from None
            call_command("check")
