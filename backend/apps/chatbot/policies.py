from rest_framework.exceptions import PermissionDenied

from .constants import DESTINATIONS
from .responses import GUIDANCE

PUBLIC = {"flight_search", "destinations", "promotions", "checkin", "registration", "login"}


def check_role(user):
    if user.is_authenticated and user.role != "CLIENTE":
        raise PermissionDenied("El asistente comercial está disponible para visitantes y clientes.")


def action(destination, label="Continuar", parameters=None):
    if destination not in DESTINATIONS:
        raise ValueError("Invalid destination")
    return {
        "type": "navigate",
        "destination": destination,
        "label": label,
        "parameters": parameters or {},
    }


def guidance(intent, user):
    message, destination = GUIDANCE.get(intent, GUIDANCE["unknown"])
    if not user.is_authenticated and (
        destination not in PUBLIC or intent in {"reserve_tickets", "purchase_tickets"}
    ):
        message += (
            " Para esta operación inicia sesión o crea una cuenta. Puedes busc"
            "ar vuelos sin registrarte."
        )
        destination = "login"
    elif (
        user.is_authenticated
        and not user.is_email_verified
        and (destination not in PUBLIC or intent in {"reserve_tickets", "purchase_tickets"})
    ):
        message += " Verifica primero tu correo desde tu perfil."
        destination = "profile"
    return message, action(destination)
