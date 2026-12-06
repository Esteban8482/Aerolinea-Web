from django.core.management.base import BaseCommand

from apps.communications.services import process_message_notifications


class Command(BaseCommand):
    help = (
        "Envía avisos por correo pendientes de respuestas de administradores "
        "en mensajería (HU-019)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=100)

    def handle(self, *args, **options):
        sent, failed = process_message_notifications(batch_size=options["batch_size"])
        self.stdout.write(f"message_notifications sent={sent} failed={failed}")
