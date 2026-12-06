"""Bounded structured dialogue; no transcript persistence."""

from datetime import date

from django.utils import timezone

from .constants import FIELDS, INTENTS

QUESTIONS = {
    "origen_id": "¿Desde qué ciudad deseas viajar?",
    "destino_id": "¿A qué ciudad deseas viajar?",
    "tipo_trayecto": "¿Solo ida o ida y regreso?",
    "fecha_salida": "¿En qué fecha deseas salir?",
    "fecha_regreso": "¿En qué fecha deseas regresar?",
    "pasajeros": "¿Cuántas personas viajan? Puedes buscar de una a cinco.",
    "clase": "¿Prefieres económica, primera clase o cualquier clase?",
}


def new_state(owner):
    return {
        "version": 1,
        "owner": owner,
        "intent": "unknown",
        "pending_field": None,
        "criteria": dict.fromkeys(FIELDS),
        "class_selected": False,
        "updated_at": timezone.now().timestamp(),
        "selections": {},
        "unknowns": 0,
    }


def load_state(raw, owner):
    if not isinstance(raw, dict):
        return new_state(owner)
    try:
        if (
            raw["version"] != 1
            or raw["owner"] != owner
            or not 0 <= timezone.now().timestamp() - raw["updated_at"] < 1800
        ):
            return new_state(owner)
        if (
            raw.get("intent") not in INTENTS
            or type(raw.get("unknowns")) is not int
            or not 0 <= raw["unknowns"] <= 3
        ):
            return new_state(owner)
        c = raw["criteria"]
        if set(c) != set(FIELDS) or raw["pending_field"] not in (*FIELDS, None):
            return new_state(owner)
        for field in ("origen_id", "destino_id", "pasajeros"):
            if c[field] is not None and (type(c[field]) is not int or c[field] < 1):
                return new_state(owner)
        if c["pasajeros"] is not None and c["pasajeros"] > 5:
            return new_state(owner)
        for field in ("fecha_salida", "fecha_regreso"):
            if c[field] is not None:
                date.fromisoformat(c[field])
        if c["tipo_trayecto"] not in (None, "UNICO", "COMPLETO") or c["clase"] not in (
            None,
            "ECONOMICA",
            "PRIMERA_CLASE",
        ):
            return new_state(owner)
        if (
            type(raw["class_selected"]) is not bool
            or not isinstance(raw.get("selections"), dict)
            or len(raw["selections"]) > 8
        ):
            return new_state(owner)
        return raw
    except (KeyError, TypeError, ValueError):
        return new_state(owner)


def missing(state):
    for field in FIELDS:
        if field == "fecha_regreso" and state["criteria"]["tipo_trayecto"] != "COMPLETO":
            continue
        if field == "clase":
            if not state["class_selected"]:
                return field
        elif state["criteria"][field] is None:
            return field
    return None


def update(state, values):
    state["criteria"].update(values)
    if "clase" in values:
        state["class_selected"] = True
    if state["criteria"]["tipo_trayecto"] == "UNICO":
        state["criteria"]["fecha_regreso"] = None
    c = state["criteria"]
    if c["fecha_salida"] and c["fecha_regreso"] and c["fecha_regreso"] < c["fecha_salida"]:
        c["fecha_regreso"] = None
        return {"fecha_regreso": "El regreso no puede ser anterior a la salida. ¿Cuándo regresas?"}
    return {}
