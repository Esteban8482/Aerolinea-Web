from io import BytesIO

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email


class Command(BaseCommand):
    help = "Explicit Alas transport smoke test; acceptance does not confirm delivery."

    def add_arguments(self, parser):
        parser.add_argument("--to", required=True)
        parser.add_argument("--pdf", action="store_true")

    def handle(self, *args, **options):
        try:
            validate_email(options["to"])
            message = EmailMultiAlternatives(
                "Alas — prueba de correo",
                "Prueba explícita de correo Alas.",
                settings.DEFAULT_FROM_EMAIL,
                [options["to"]],
            )
            message.attach_alternative("<p>Prueba explícita de correo Alas.</p>", "text/html")
            if options["pdf"]:
                from reportlab.pdfgen import canvas

                output = BytesIO()
                document = canvas.Canvas(output)
                document.drawString(72, 720, "Alas - synthetic test document")
                document.save()
                message.attach("alas-test.pdf", output.getvalue(), "application/pdf")
            if message.send() != 1:
                raise ValueError
        except Exception:
            raise CommandError(
                "Email transport failed; check sanitized provider configuration."
            ) from None
        self.stdout.write("Email accepted by configured transport; recipient delivery unverified.")
