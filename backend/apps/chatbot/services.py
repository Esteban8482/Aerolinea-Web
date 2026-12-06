import re
import secrets

from django.utils import timezone
from rest_framework.exceptions import ValidationError

from . import domain
from .dialogue import QUESTIONS, missing, new_state, update
from .entities import extract, today_for
from .intents import classify, normalize
from .policies import action, guidance


def response(
    state, message, intent="search_flights", status="guidance", navigation=None, choices=()
):
    selections = {}
    suggestions = []
    for label, value in list(choices)[:8]:
        token = secrets.token_urlsafe(18)
        selections[token] = value
        suggestions.append({"label": label[:100], "selection_id": token})
    state["selections"] = selections
    state["updated_at"] = timezone.now().timestamp()
    return {
        "message": message,
        "intent": intent,
        "status": status,
        "criteria": state["criteria"].copy(),
        "suggestions": suggestions,
        "action": navigation,
    }


def default_choices(user):
    return [
        ("Buscar vuelos", {"message": "buscar vuelos"}),
        (
            "Crear cuenta" if not user.is_authenticated else "Mis viajes",
            {"message": "registrarme" if not user.is_authenticated else "mis viajes"},
        ),
        ("Check-in y pasabordo", {"message": "pasabordo"}),
        ("Soporte", {"message": "soporte"}),
    ]


def welcome(state, user):
    return response(
        state,
        (
            "¡Hola! Soy el asistente de Alas. Puedes continuar tu búsqueda gua"
            "rdada o reiniciar. No compartas datos personales ni claves."
        ),
        "greeting",
        choices=default_choices(user),
    )


def process(state, payload, user):
    selected = None
    if "selection_id" in payload:
        selected = state["selections"].get(payload["selection_id"])
        if not selected:
            raise ValidationError("La opción venció o no es válida. Solicita nuevas opciones.")
        text = selected.get("message", "")
    else:
        text = payload["message"]
    folded = normalize(text)
    if re.search(
        (
            "\\b(?:mi (?:clave|contrasena|password)|otp|cvv|codigo de verificac"
            "ion|numero de tarjeta|cedula|documento de identidad)\\b|\\b\\d{6,}\\b"
        ),
        folded,
    ):
        return response(
            state,
            (
                "No compartas contraseñas, códigos, documentos ni datos financiero"
                "s. Usa el formulario seguro de la aplicación."
            ),
            "help",
            navigation=action("flight_search", "Buscar vuelos"),
        )
    intent = classify(text)
    if intent == "restart":
        owner = state["owner"]
        state.clear()
        state.update(new_state(owner))
        return welcome(state, user)
    catalogue = domain.cities()
    origin = next((c for c in catalogue if c.pk == state["criteria"]["origen_id"]), None)
    values, errors, city_choices = extract(
        text, catalogue, state["pending_field"], today_for(origin)
    )
    if values.get("origen_id") and values["origen_id"] != state["criteria"]["origen_id"]:
        origin = next(city for city in catalogue if city.pk == values["origen_id"])
        values, errors, city_choices = extract(
            text, catalogue, state["pending_field"], today_for(origin)
        )
    if selected and "field" in selected:
        field = selected["field"]
        value = selected["value"]
        if field in {"origen_id", "destino_id"} and not any(c.pk == value for c in catalogue):
            raise ValidationError("La ciudad ya no está disponible.")
        values[field] = value
        errors.pop(field, None)
    if intent == "unknown" and not values:
        state["unknowns"] = min(3, state.get("unknowns", 0) + 1)
        if state["unknowns"] >= 3:
            message, navigation = guidance("unknown", user)
            return response(state, message, "unknown", "unknown", navigation, default_choices(user))
    elif values:
        state["unknowns"] = 0
    searching = (
        intent in {"search_flights", "reserve_tickets", "purchase_tickets", "modify_search"}
        or (intent == "unknown" and (values or errors or state["intent"] == "search_flights"))
        or (selected and "field" in selected)
    )
    if not searching:
        message, navigation = guidance(intent, user)
        return response(
            state,
            message,
            intent,
            "unknown" if intent == "unknown" else "guidance",
            navigation,
            default_choices(user),
        )
    state["intent"] = "search_flights"
    # A correction may name a slot without supplying its replacement value.
    correction_field = None
    if intent == "modify_search":
        if "fecha" in folded:
            correction_field = "fecha_regreso" if "regreso" in folded else "fecha_salida"
        elif "destino" in folded:
            correction_field = "destino_id"
        elif "clase" in folded:
            correction_field = "clase"
        elif "pasajeros" in folded:
            correction_field = "pasajeros"
        elif "origen" in folded:
            correction_field = "origen_id"
        if correction_field and correction_field not in values:
            state["criteria"][correction_field] = None
            if correction_field == "clase":
                state["class_selected"] = False
            state["pending_field"] = correction_field
    if values.get("tipo_trayecto") == "UNICO" and "fecha_regreso" in values:
        errors["tipo_trayecto"] = (
            "Indicaste solo ida y una fecha de regreso. ¿Solo ida o ida y regreso?"
        )
        values.pop("fecha_regreso")
    errors.update(update(state, values))
    c = state["criteria"]
    origin = next((city for city in catalogue if city.pk == c["origen_id"]), None)
    valid_ids = {city.pk for city in catalogue}
    for field in ("origen_id", "destino_id"):
        if c[field] is not None and c[field] not in valid_ids:
            c[field] = None
            errors[field] = "Esa ciudad ya no está disponible. Elige otra."
    if c["fecha_salida"] and c["fecha_salida"] < today_for(origin).isoformat():
        c["fecha_salida"] = None
        errors["fecha_salida"] = "La fecha de salida ya pasó. ¿Cuándo deseas salir?"
    if c["origen_id"] and c["destino_id"]:
        if c["origen_id"] == c["destino_id"]:
            errors["destino_id"] = "Origen y destino deben ser diferentes."
        elif not domain.route_exists(c["origen_id"], c["destino_id"]):
            errors["destino_id"] = (
                "No tenemos una ruta directa activa entre esas ciudades. Elige otro destino."
            )
        elif c["tipo_trayecto"] == "COMPLETO" and not domain.route_exists(
            c["destino_id"], c["origen_id"]
        ):
            errors["tipo_trayecto"] = "No hay ruta de regreso activa. Elige solo ida u otra ruta."
    if errors:
        field = next(iter(errors))
        state["pending_field"] = field
        for invalid in errors:
            c[invalid] = None
            if invalid == "clase":
                state["class_selected"] = False
        options = [
            (city.nombre, {"field": field, "value": city.pk})
            for city in city_choices.get(field, [])
        ]
        return response(
            state,
            errors[field],
            status="clarification",
            navigation=action("flight_search", "Buscar vuelos"),
            choices=options,
        )
    pending = missing(state)
    # Explicit request to change an already complete field still needs an answer.
    if correction_field and correction_field not in values:
        pending = correction_field
    state["pending_field"] = pending
    if pending:
        options = []
        if pending == "tipo_trayecto":
            options = [
                ("Solo ida", {"field": pending, "value": "UNICO"}),
                ("Ida y regreso", {"field": pending, "value": "COMPLETO"}),
            ]
        elif pending == "clase":
            options = [
                (label, {"field": pending, "value": value})
                for label, value in [
                    ("Económica", "ECONOMICA"),
                    ("Primera clase", "PRIMERA_CLASE"),
                    ("Cualquier clase", None),
                ]
            ]
        prefix = ""
        if intent in {"purchase_tickets", "reserve_tickets"}:
            prefix = guidance(intent, user)[0] + " "
        return response(state, prefix + QUESTIONS[pending], status="collecting", choices=options)
    params = domain.validate_criteria(c)
    available = domain.has_availability(c)
    message = (
        "Tu búsqueda está preparada. Consulta los vuelos disponibles."
        if available
        else (
            "No hay vuelos disponibles para esos criterios. Puedes modificar f"
            "echa, pasajeros o clase en la búsqueda."
        )
    )
    if intent in {"purchase_tickets", "reserve_tickets"}:
        message += " " + guidance(intent, user)[0]
    return response(
        state,
        message,
        status="ready",
        navigation=action("flight_search", "Buscar vuelos", params),
        choices=[
            ("Cambiar fecha", {"message": "Cambia la fecha de salida"}),
            ("Cambiar pasajeros", {"message": "Cambia los pasajeros"}),
            ("Cambiar clase", {"message": "Cambia la clase"}),
        ],
    )
