"""Focused rendering, eligibility and shared email-delivery regression."""

import re
from datetime import date, time
from types import SimpleNamespace

import pytest
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from rest_framework.exceptions import ValidationError

from apps.sales.checkin import boarding_pdf


def sample_ticket(cabin="ECONOMICA"):
    return SimpleNamespace(
        estado="ACTIVO",
        checkin_confirmado=True,
        clase=cabin,
        codigo_tiquete="ABC123-01",
        viajero=SimpleNamespace(nombres="Ángela María", apellidos="Muñoz Núñez"),
        silla=SimpleNamespace(numero_silla=1 if cabin == "PRIMERA_CLASE" else 26),
        compra=SimpleNamespace(localizador="ABC123"),
        vuelo=SimpleNamespace(
            tipo_vuelo="NACIONAL",
            estado="PROGRAMADO",
            codigo_vuelo="XX0042",
            fecha_salida=date(2026, 12, 12),
            hora_salida=time(23, 30, 17),
            fecha_llegada=date(2026, 12, 13),
            hora_llegada=time(14, 5, 22),
            ruta=SimpleNamespace(
                origen=SimpleNamespace(nombre="Bogotá", zona_horaria="America/Bogota"),
                destino=SimpleNamespace(nombre="Madrid", zona_horaria="Europe/Madrid"),
            ),
        ),
    )


@pytest.mark.parametrize(
    "cabin,label", [("ECONOMICA", "Económica"), ("PRIMERA_CLASE", "Primera clase")]
)
@pytest.mark.parametrize("long_values", [False, True, "maximum"])
def test_boarding_pass_layout_and_complete_values(monkeypatch, cabin, label, long_values):
    ticket = sample_ticket(cabin)
    if long_values:
        ticket.viajero.nombres = "Ángela María Alejandra José " * 3
        ticket.viajero.apellidos = "Muñoz Núñez Fernández " * 4
        ticket.vuelo.ruta.origen.nombre = "San José de la Ciudad de los Ángeles del Río Grande"
        ticket.vuelo.ruta.destino.nombre = "Santa María de la Concepción de los Altos de España"
    if long_values == "maximum":
        ticket.viajero.nombres = "W" * 80
        ticket.viajero.apellidos = "Ñ" * 80
        ticket.vuelo.ruta.origen.nombre = "W" * 80
        ticket.vuelo.ruta.destino.nombre = "Á" * 80
    text = []
    boxes = []
    actual_canvas = canvas.Canvas

    class MeasuredCanvas(actual_canvas):
        def drawString(self, x, y, value, *args, **kwargs):
            # Check every real text placement against its page, with actual font metrics.
            assert x >= 0 and y >= 0
            assert x + stringWidth(value, self._fontname, self._fontsize) <= self._pagesize[0]
            assert y + self._fontsize <= self._pagesize[1]
            assert self._fontsize >= 8
            boxes.append(
                (x, y, x + stringWidth(value, self._fontname, self._fontsize), y + self._fontsize)
            )
            text.append(value)
            return super().drawString(x, y, value, *args, **kwargs)

    monkeypatch.setattr(canvas, "Canvas", MeasuredCanvas)
    data = boarding_pdf(ticket)
    assert data.startswith(b"%PDF-")
    assert len(re.findall(rb"/Type\s*/Page\b", data)) == 1
    assert b"/MediaBox [ 0 0 566.9291 255.1181 ]" in data
    assert b"/Subtype /Image" in data  # Embedded existing brand, not a remote asset.
    for index, box in enumerate(boxes):
        for other in boxes[index + 1 :]:
            assert (
                box[2] <= other[0] or other[2] <= box[0] or box[3] <= other[1] or other[3] <= box[1]
            ), (box, other)
    drawn = " ".join(text)
    for value in [
        ticket.viajero.nombres,
        ticket.viajero.apellidos,
        ticket.vuelo.ruta.origen.nombre,
        ticket.vuelo.ruta.destino.nombre,
        "XX0042",
        "1A" if cabin == "PRIMERA_CLASE" else "8A",
        "ABC123",
        "ABC123-01",
        label,
        "12/12/2026",
        "13/12/2026",
        "23:30",
        "14:05",
    ]:
        assert "".join(value.split()) in "".join(drawn.split())
    assert "ECONOMICA" not in drawn and "PRIMERA_CLASE" not in drawn
    assert "America/" not in drawn and "Europe/" not in drawn
    assert "Salida · Hora local" in drawn and "Llegada · Hora local" in drawn
    assert not any(value in drawn for value in ["Terminal", "Puerta", "Equipaje", "Documento"])


@pytest.mark.parametrize(
    "attribute,value",
    [("estado", "CANCELADO"), ("checkin_confirmado", False), ("vuelo.estado", "CANCELADO")],
)
def test_boarding_pass_eligibility_is_preserved(attribute, value):
    ticket = sample_ticket()
    target = ticket
    if "." in attribute:
        _, attribute = attribute.split(".")
        target = ticket.vuelo
    setattr(target, attribute, value)
    with pytest.raises(ValidationError):
        boarding_pdf(ticket)


@pytest.mark.django_db(transaction=True)
def test_email_attachment_uses_branded_renderer(cliente_con_billetera, vuelo_nacional, monkeypatch):
    from datetime import timedelta
    from unittest.mock import patch

    from django.core import mail

    from apps.sales.checkin import confirm_checkin
    from apps.sales.journey_mail import process_journey_emails
    from apps.sales.services import comprar_tiquetes

    drawn = []
    original_draw = canvas.Canvas.drawString

    def record_draw(pdf, x, y, text, *args, **kwargs):
        drawn.append(text)
        return original_draw(pdf, x, y, text, *args, **kwargs)

    monkeypatch.setattr(canvas.Canvas, "drawString", record_draw)
    purchase = comprar_tiquetes(
        cliente=cliente_con_billetera,
        vuelo_id=vuelo_nacional.pk,
        viajeros_data=[
            dict(
                documento="BOARDMAIL01",
                tipo_documento="CC",
                nombres="Ángela",
                apellidos="Muñoz",
                fecha_nacimiento=date(1990, 1, 1),
                genero="F",
                telefono="3001234567",
                correo="boarding@example.invalid",
                nombre_contacto="Contacto",
                telefono_contacto="3007654321",
            )
        ],
        accepted_total=vuelo_nacional.costo_persona_economica,
    )
    ticket = purchase.tiquetes.get()
    with patch(
        "django.utils.timezone.now", return_value=vuelo_nacional.salida_utc - timedelta(hours=1)
    ):
        confirm_checkin([ticket.pk], cliente_con_billetera)
        sent, failed = process_journey_emails()
    assert sent >= 1 and failed == 0
    message = next(message for message in mail.outbox if message.subject == "Pasabordo")
    attachment = message.attachments[0]
    assert attachment.mimetype == "application/pdf"
    assert attachment.content.startswith(b"%PDF-")
    assert b"/Subtype /Image" in attachment.content
    assert b"/MediaBox [ 0 0 566.9291 255.1181 ]" in attachment.content
    assert message.to == ["boarding@example.invalid"]

    from apps.flights.seat_codes import seat_code

    assert seat_code(vuelo_nacional.tipo_vuelo, ticket.silla.numero_silla, ticket.clase) in drawn
