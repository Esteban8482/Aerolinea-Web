from django.core.management.base import BaseCommand

from apps.wallets.payment_services import process_withdrawal_emails


class Command(BaseCommand):
    help = "Envía códigos 2FA pendientes de retiros de billetera (HU-011)."

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=100)

    def handle(self, *args, **options):
        sent, failed = process_withdrawal_emails(batch_size=options["batch_size"])
        self.stdout.write(f"withdrawal_emails sent={sent} failed={failed}")
