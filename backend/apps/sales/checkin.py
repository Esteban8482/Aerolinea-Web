import hashlib
import secrets
from datetime import timedelta
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.utils import timezone
from rest_framework.exceptions import APIException, NotFound, PermissionDenied, ValidationError

from apps.flights.models import EstadoVuelo
from apps.flights.seat_codes import seat_code

from .events import audit
from .locking import inventory_transaction
from .models import EstadoCheckin, EstadoTiquete, GuestAccess, JourneyNotification, Tiquete
from .rules import client_required
from .services import change_seat


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


@inventory_transaction
def request_link(locator, document_type, document, email):
    base = getattr(settings, "GUEST_CHECKIN_FRONTEND_URL", "")
    parsed = urlsplit(base)
    if (
        not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or parsed.scheme not in ("https", "http")
        or (not settings.DEBUG and parsed.scheme != "https")
    ):
        error = APIException("El acceso rápido aún no está configurado.")
        error.status_code = 503
        error.default_code = "guest_access_unavailable"
        raise error
    tickets = Tiquete.objects.filter(
        compra__localizador=locator.upper(),
        viajero__tipo_documento__iexact=document_type.strip(),
        viajero__documento__iexact=document.strip(),
        viajero__correo__iexact=email.strip(),
        estado=EstadoTiquete.ACTIVO,
        vuelo__estado=EstadoVuelo.PROGRAMADO,
        vuelo__salida_utc__gt=timezone.now(),
    ).select_related("viajero", "compra")
    ticket = tickets.first()
    if ticket is None:
        return
    old_access = GuestAccess.objects.filter(
        compra=ticket.compra, viajero=ticket.viajero, revoked_at__isnull=True
    )
    JourneyNotification.objects.filter(guest_access__in=old_access, sent_at__isnull=True).update(
        cancelled_at=timezone.now(), body=""
    )
    old_access.update(revoked_at=timezone.now())
    token = secrets.token_urlsafe(32)
    access = GuestAccess.objects.create(
        token_digest=digest(token), compra=ticket.compra, viajero=ticket.viajero
    )
    # Fragment keeps the credential out of ordinary HTTP URL/access logs.
    JourneyNotification.objects.create(
        recipient=ticket.viajero.correo,
        subject="Acceso seguro al check-in",
        guest_access=access,
        body=(
            f"Abre {base}#token={token}. Acceso limitado a tus tiquetes hasta "
            f"el cierre de check-in de cada vuelo."
        ),
    )


def authorized_tickets(actor=None, token=None):
    if actor and actor.is_authenticated and actor.role == "ROOT":
        raise PermissionDenied()
    if token:
        access = GuestAccess.objects.filter(
            token_digest=digest(token), revoked_at__isnull=True
        ).first()
        if access is None:
            raise PermissionDenied()
        return Tiquete.objects.filter(
            compra_id=access.compra_id,
            viajero_id=access.viajero_id,
            vuelo__salida_utc__gt=timezone.now(),
            vuelo__estado=EstadoVuelo.PROGRAMADO,
            estado=EstadoTiquete.ACTIVO,
        )
    client_required(actor, require_verified=False)
    return Tiquete.objects.filter(compra__cliente=actor)


def check_window(ticket, now):
    if (
        ticket.estado != EstadoTiquete.ACTIVO
        or ticket.vuelo.estado != EstadoVuelo.PROGRAMADO
        or not ticket.vuelo.salida_utc - timedelta(hours=24) <= now < ticket.vuelo.salida_utc
    ):
        raise ValidationError(
            "El check-in solo está disponible durante las 24 horas anteriores a la salida."
        )


@inventory_transaction
def confirm_checkin(ticket_ids, actor=None, token=None):
    if not ticket_ids or len(ticket_ids) != len(set(ticket_ids)) or len(ticket_ids) > 10:
        raise ValidationError("Selecciona entre 1 y 10 tiquetes distintos.")
    tickets = list(
        authorized_tickets(actor, token)
        .select_for_update()
        .select_related("vuelo", "viajero")
        .filter(pk__in=ticket_ids)
        .order_by("pk")
    )
    if len(tickets) != len(ticket_ids):
        raise NotFound()
    if len({t.compra_id for t in tickets}) != 1:
        raise ValidationError("Selecciona tiquetes del mismo localizador.")
    now = timezone.now()
    for ticket in tickets:
        check_window(ticket, now)
    for ticket in tickets:
        if ticket.estado_checkin == EstadoCheckin.CONFIRMADO:
            continue
        ticket.estado_checkin = EstadoCheckin.CONFIRMADO
        ticket.fecha_checkin = now
        ticket.save(update_fields=["estado_checkin", "fecha_checkin"])
        audit(actor if not token else None, "checkin_confirmed", ticket)
        JourneyNotification.objects.create(
            recipient=ticket.viajero.correo,
            subject="Pasabordo",
            body=f"Check-in confirmado para el tiquete {ticket.codigo_tiquete}.",
            ticket=ticket,
            boarding_pass=True,
        )
    return tickets


@inventory_transaction
def guest_change_seat(ticket_id, seat_id, token):
    ticket = (
        authorized_tickets(token=token)
        .select_for_update()
        .select_related("vuelo")
        .filter(pk=ticket_id)
        .first()
    )
    if ticket is None:
        raise NotFound()
    return change_seat(ticket, seat_id)


def _boarding_text(pdf, text, x, top, width, height, *, size, minimum=8, bold=False):
    """Fit whole values within a fixed block; wrap rather than discard characters."""
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase.pdfmetrics import stringWidth

    font = "Helvetica-Bold" if bold else "Helvetica"
    text = " ".join(str(text).split())
    while True:
        lines = simpleSplit(text, font, size, width)
        # simpleSplit keeps individual long words intact. Break those as a last resort.
        wrapped = []
        for line in lines:
            part = ""
            for character in line:
                if part and stringWidth(part + character, font, size) > width:
                    wrapped.append(part)
                    part = ""
                part += character
            if part:
                wrapped.append(part)
        leading = size * 1.15
        if len(wrapped) * leading <= height or size <= minimum:
            break
        size = max(minimum, size - 0.25)
    pdf.setFont(font, size)
    for index, line in enumerate(wrapped):
        pdf.drawString(x, top - size - index * leading, line)


def boarding_pdf(ticket):
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    if (
        ticket.estado != EstadoTiquete.ACTIVO
        or not ticket.checkin_confirmado
        or ticket.vuelo.estado == EstadoVuelo.CANCELADO
    ):
        raise ValidationError(
            "El pasabordo no está disponible; revisa el estado del tiquete y del check-in."
        )
    # Same renderer for buyer/guest downloads and the existing email outbox.
    stream = BytesIO()
    width, height = 200 * mm, 90 * mm
    pdf = canvas.Canvas(stream, pagesize=(width, height))
    pdf.setTitle("Pasabordo · Alas")
    pdf.setAuthor("Alas")
    purple = HexColor("#500099")
    pink = HexColor("#ff4988")
    ink = HexColor("#191524")
    muted = HexColor("#625c70")
    border = HexColor("#ded5e6")
    soft = HexColor("#f0e7fa")
    margin = 6 * mm
    panel_x = 403
    flight = ticket.vuelo

    pdf.setFillColor(white)
    pdf.rect(0, 0, width, height, stroke=0, fill=1)
    pdf.setFillColor(purple)
    pdf.rect(0, height - 45, width, 45, stroke=0, fill=1)
    # Faithful raster capture of the existing Header brand; available in ./backend.
    logo = Path(__file__).resolve().parent / "assets" / "alas-logo.png"
    pdf.drawImage(
        str(logo), margin, height - 34, width=88, height=26, preserveAspectRatio=True, mask="auto"
    )
    pdf.setFillColor(white)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawRightString(width - margin, height - 28, "Pasabordo")
    pdf.setFillColor(pink)
    pdf.rect(0, height - 48, width, 3, stroke=0, fill=1)

    pdf.setFillColor(soft)
    pdf.roundRect(panel_x, 36, width - panel_x - margin, 160, 8, stroke=0, fill=1)

    def label(text, x, y):
        pdf.setFillColor(muted)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(x, y, text)
        pdf.setFillColor(ink)

    label("PASAJERO", margin, 197)
    _boarding_text(
        pdf,
        f"{ticket.viajero.nombres} {ticket.viajero.apellidos}",
        margin,
        191,
        panel_x - margin - 16,
        37,
        size=14,
        bold=True,
    )

    city_width = 156
    destination_x = 221
    label("ORIGEN", margin, 145)
    label("DESTINO", destination_x, 145)
    pdf.setFillColor(purple)
    _boarding_text(
        pdf, flight.ruta.origen.nombre, margin, 137, city_width, 47, size=21, minimum=8, bold=True
    )
    _boarding_text(
        pdf,
        flight.ruta.destino.nombre,
        destination_x,
        137,
        panel_x - destination_x - 16,
        47,
        size=21,
        minimum=8,
        bold=True,
    )
    # A simple direction indicator, without invented airport/operational information.
    pdf.setStrokeColor(purple)
    pdf.setLineWidth(1.2)
    pdf.line(182, 124, 204, 124)
    pdf.line(199, 128, 204, 124)
    pdf.line(199, 120, 204, 124)

    pdf.setStrokeColor(border)
    pdf.setLineWidth(0.5)
    pdf.line(margin, 87, panel_x - 16, 87)
    for x, title, date_value, time_value in (
        (margin, "Salida · Hora local", flight.fecha_salida, flight.hora_salida),
        (destination_x, "Llegada · Hora local", flight.fecha_llegada, flight.hora_llegada),
    ):
        label(title, x, 74)
        pdf.setFont("Helvetica", 11)
        pdf.drawString(x, 58, date_value.strftime("%d/%m/%Y"))
        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawString(x, 39, time_value.strftime("%H:%M"))

    panel_left = panel_x + 12
    panel_width = width - margin - panel_left - 10
    label("VUELO", panel_left, 181)
    _boarding_text(pdf, flight.codigo_vuelo, panel_left, 177, panel_width, 19, size=15, bold=True)
    label("SILLA", panel_left, 145)
    _boarding_text(
        pdf,
        seat_code(flight.tipo_vuelo, ticket.silla.numero_silla, ticket.clase),
        panel_left,
        141,
        panel_width,
        26,
        size=22,
        bold=True,
    )
    label("CLASE", panel_left, 108)
    _boarding_text(
        pdf,
        {"ECONOMICA": "Económica", "PRIMERA_CLASE": "Primera clase"}[ticket.clase],
        panel_left,
        104,
        panel_width,
        26,
        size=11,
        bold=True,
    )
    label("LOCALIZADOR", panel_left, 68)
    _boarding_text(
        pdf, ticket.compra.localizador, panel_left, 63, panel_width, 20, size=15, bold=True
    )

    pdf.setStrokeColor(border)
    pdf.line(margin, 28, width - margin, 28)
    label("TIQUETE", margin, 13)
    _boarding_text(
        pdf, ticket.codigo_tiquete, margin + 44, 22, width - 2 * margin - 44, 16, size=10, bold=True
    )
    pdf.showPage()
    pdf.save()
    return stream.getvalue()
