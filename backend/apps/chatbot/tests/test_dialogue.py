from django.contrib.auth.models import AnonymousUser

from apps.chatbot.dialogue import load_state, new_state
from apps.chatbot.services import process


def test_full_and_corrections(catalogue):
    state = new_state("anonymous")
    user = AnonymousUser()
    result = process(
        state,
        {
            "message": (
                "Quiero viajar de Pereira a Bogotá el 15 de diciembre, solo ida, d"
                "os personas en económica"
            )
        },
        user,
    )
    assert result["status"] == "ready"
    assert result["criteria"]["pasajeros"] == 2
    assert result["action"]["destination"] == "flight_search"
    result = process(state, {"message": "Somos cuatro"}, user)
    assert result["criteria"]["pasajeros"] == 4
    process(state, {"message": "soporte"}, user)
    assert state["criteria"]["pasajeros"] == 4
    result = process(state, {"message": "Que sea solo ida"}, user)
    assert result["criteria"]["fecha_regreso"] is None


def test_progressive(catalogue):
    state = new_state("anonymous")
    user = AnonymousUser()
    for text, field in [
        ("vuelos", "origen_id"),
        ("Pereira", "destino_id"),
        ("Bogotá", "tipo_trayecto"),
        ("ida y vuelta", "fecha_salida"),
        ("en 3 días", "fecha_regreso"),
        ("en 5 días", "pasajeros"),
        ("somos tres", "clase"),
    ]:
        result = process(state, {"message": text}, user)
        assert state["pending_field"] == field, result
    result = process(state, {"message": "cualquier clase"}, user)
    assert result["status"] == "ready"
    assert result["criteria"]["clase"] is None
    assert process(state, {"message": "reiniciar"}, user)["criteria"]["origen_id"] is None


def test_invalid_state():
    state = new_state("one")
    assert load_state(state, "two")["criteria"]["origen_id"] is None
    state["updated_at"] = 0
    assert load_state(state, "one")["updated_at"] > 0
    assert load_state({"version": 1}, "one")["version"] == 1


def test_corrections_and_unknowns(catalogue):
    state = new_state("anonymous")
    user = AnonymousUser()
    process(
        state,
        {"message": ("de Pereira a Bogotá en 5 días ida y vuelta dos personas económica")},
        user,
    )
    assert state["criteria"]["origen_id"] is not None
    process(state, {"message": "en 10 días"}, user)
    result = process(state, {"message": "Mejor desde Medellín"}, user)
    assert state["criteria"]["origen_id"] == next(c.pk for c in catalogue if c.nombre == "Medellín")
    assert result["criteria"]["pasajeros"] == 2
    process(state, {"message": "Que sea solo ida"}, user)
    assert state["criteria"]["fecha_regreso"] is None
    result = process(state, {"message": "Cambia el destino a Cartagena"}, user)
    assert result["criteria"]["destino_id"] == next(
        c.pk for c in catalogue if c.nombre == "Cartagena"
    )
    for _ in range(3):
        result = process(state, {"message": "xyzabc"}, user)
    assert result["status"] == "unknown"
    assert result["action"]["destination"] == "flight_search"


def test_city_choice_and_forgery(catalogue):
    import pytest
    from rest_framework.exceptions import ValidationError

    state = new_state("anonymous")
    user = AnonymousUser()
    result = process(state, {"message": "viajar de Medellín a Cartagen"}, user)
    # High confidence typo resolves automatically.
    assert result["criteria"]["destino_id"] == next(
        c.pk for c in catalogue if c.nombre == "Cartagena"
    )
    result = process(state, {"message": "Cambia el destino a Santa M"}, user)
    assert result["status"] == "clarification"
    assert result["suggestions"]
    token = result["suggestions"][0]["selection_id"]
    result = process(state, {"selection_id": token}, user)
    assert result["criteria"]["destino_id"] is not None
    with pytest.raises(ValidationError):
        process(state, {"selection_id": token}, user)


def test_same_city_and_contradiction(catalogue):
    state = new_state("anonymous")
    user = AnonymousUser()
    result = process(state, {"message": "de Pereira a Pereira"}, user)
    assert result["status"] == "clarification"
    assert result["criteria"]["destino_id"] is None
    result = process(
        state, {"message": "a Bogotá solo ida salida en 3 días regreso en 4 días"}, user
    )
    assert result["status"] == "clarification"


def test_named_slot_corrections(catalogue):
    state = new_state("anonymous")
    user = AnonymousUser()
    process(
        state,
        {"message": "de Pereira a Bogotá en 3 días ida y vuelta dos personas económica"},
        user,
    )
    process(state, {"message": "en 6 días"}, user)
    for text, field, answer in [
        ("Cambia la fecha de regreso", "fecha_regreso", "en 7 días"),
        ("Cambia la clase", "clase", "cualquier clase"),
        ("Cambia los pasajeros", "pasajeros", "cuatro"),
    ]:
        result = process(state, {"message": text}, user)
        assert result["status"] == "collecting"
        assert state["pending_field"] == field
        result = process(state, {"message": answer}, user)
        assert result["status"] == "ready"
