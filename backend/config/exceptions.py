import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import JsonResponse
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler, set_rollback

logger = logging.getLogger(__name__)


def api_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)
    response = exception_handler(exc, context)
    if response is None:
        set_rollback()
        logger.error("unhandled_api_error")
        return Response(
            {"code": "internal_error", "message": "Error interno del servidor.", "details": {}},
            status=500,
        )
    code = getattr(exc, "default_code", "request_error")
    if isinstance(exc, PermissionDenied) and str(exc.detail).startswith("CSRF Failed"):
        code = "csrf_failed"
    if (
        isinstance(exc, PermissionDenied)
        and getattr(exc.detail, "code", None) == "email_not_verified"
    ):
        code = "email_not_verified"
    if isinstance(exc, ValidationError):
        message, details = "Revisa los datos enviados.", response.data
    else:
        messages = {
            "current_password_invalid": "La contraseña actual no es correcta.",
            "credentials_changed": (
                "Las credenciales cambiaron durante la operación. Inicia sesión de nuevo."
            ),
            "invalid_credentials": "No se pudo iniciar sesión con las credenciales enviadas.",
            "recovery_invalid": "El enlace de recuperación no es válido. Solicita uno nuevo.",
            "recovery_expired": "El enlace de recuperación venció. Solicita uno nuevo.",
            "recovery_used": "El enlace de recuperación ya fue utilizado.",
            "session_invalidated": "La sesión dejó de estar disponible. Inicia sesión de nuevo.",
            "not_authenticated": "Se requiere una sesión autenticada.",
            "permission_denied": "No tienes permiso para esta operación.",
            "csrf_failed": "No se pudo verificar la protección CSRF.",
            "not_found": "Recurso no encontrado.",
            "method_not_allowed": "Método no permitido.",
            "parse_error": "El cuerpo de la solicitud no es válido.",
            "registration_unavailable": "El registro aún no está habilitado. Intenta más tarde.",
            "email_already_registered": (
                "El correo ya está registrado. Recupera el acceso cuando esté disponible."
            ),
            "verification_invalid": "El enlace de verificación no es válido.",
            "verification_expired": (
                "El enlace venció. Solicita un nuevo envío cuando esté disponible."
            ),
            "verification_used": (
                "El enlace ya fue utilizado; no se modificó la verificación de la cuenta."
            ),
            "email_not_verified": (
                "Debes verificar tu correo electrónico para realizar esta operación."
            ),
            "throttled": (
                "Se alcanzó el límite de solicitudes. Espera el tiempo indicado y reintenta."
            ),
            "flight_not_found": "Vuelo no encontrado.",
            "flight_not_editable": "Solo los vuelos en estado programado admiten modificación.",
            "flight_not_cancellable": (
                "Solo los vuelos en estado programado pueden ser cancelados."
            ),
            "departure_in_past": (
                "La fecha y hora de salida deben ser posteriores al momento actual."
            ),
            "unauthorized_route": "Ruta no autorizada para este tipo de vuelo.",
            "duplicate_route": "Ya existe una ruta registrada entre estas ciudades.",
            "same_origin_destination": "El origen y el destino deben ser diferentes.",
            "flight_code_exhausted": (
                "Se ha agotado el rango de códigos de vuelo disponibles (máximo 9999)."
            ),
            "cancellation_reason_required": (
                "Debes indicar el motivo de la cancelación del vuelo."
            ),
            "invalid_flight_cost": "El costo por persona debe ser un valor positivo.",
            "refund_failed": (
                "Falla técnica durante el abono a las billeteras de los pasajeros afectados."
            ),
            "insufficient_wallet_balance": (
                "Saldo insuficiente en la billetera para completar la operación."
            ),
            "invalid_amount": "El monto debe ser un valor positivo.",
            "reservation_window_closed": (
                "Ya no es posible realizar reservas para este vuelo "
                "debido a la proximidad de la salida."
            ),
            "flight_not_available_for_sale": (
                "El vuelo no se encuentra disponible para venta o reserva."
            ),
            "insufficient_seats": (
                "No hay cupos suficientes disponibles en la clase seleccionada."
            ),
            "ticket_limit_exceeded": (
                "Un cliente no puede superar el límite de 5 tiquetes activos para el mismo vuelo."
            ),
            "adult_passenger_required": (
                "Al menos un viajero debe ser mayor de edad en la fecha del vuelo."
            ),
            "duplicate_passenger_in_flight": (
                "Una misma persona no puede figurar duplicada como viajero en el mismo vuelo."
            ),
            "reservation_not_active": (
                "La reserva no está vigente o ya fue utilizada o cancelada."
            ),
            "cancellation_window_closed": (
                "Se ha superado el plazo límite permitido para cancelar esta operación."
            ),
            "seat_not_available": (
                "La silla seleccionada no está disponible o no pertenece a la clase del tiquete."
            ),
            "seat_change_limit_reached": (
                "El tiquete ya ha alcanzado el límite máximo de un cambio de silla permitido."
            ),
            "checkin_already_confirmed": (
                "No es posible cambiar de silla debido a que el check-in ya fue confirmado."
            ),
            "purchase_not_cancellable": ("La compra no se encuentra en estado cancelable."),
        }
        message, details = messages.get(code, "No se pudo procesar la solicitud."), {}
    if hasattr(exc, "current_total"):
        details = {"current_total": exc.current_total}
        message = "El precio cambió. Confirma el nuevo total antes de comprar."
    response.data = {"code": code, "message": message, "details": details}
    return response


def csrf_failure(request, reason=""):
    return JsonResponse(
        {
            "code": "csrf_failed",
            "message": "No se pudo verificar la protección CSRF.",
            "details": {},
        },
        status=403,
    )


def not_found(request, exception):
    return JsonResponse(
        {"code": "not_found", "message": "Recurso no encontrado.", "details": {}}, status=404
    )


def server_error(request):
    return JsonResponse(
        {"code": "internal_error", "message": "Error interno del servidor.", "details": {}},
        status=500,
    )
