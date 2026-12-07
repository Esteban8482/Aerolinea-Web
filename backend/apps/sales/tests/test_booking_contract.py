"""Contrato compartido del formulario de viajeros, reserva y compra directa."""

from datetime import date, timedelta

import pytest

from apps.sales.serializers import ComprarTiquetesSerializer, CrearReservaSerializer

VALID = {
    "documento": "REGRESION-001",
    "tipo_documento": "CC",
    "nombres": "Persona",
    "apellidos": "Sintetica",
    "fecha_nacimiento": "1990-05-12",
    "genero": "M",
    "telefono": "3001234567",
    "correo": "persona@example.invalid",
    "nombre_contacto": "Contacto Sintetico",
    "telefono_contacto": "3007654321",
}


@pytest.mark.django_db
@pytest.mark.parametrize("serializer", [CrearReservaSerializer, ComprarTiquetesSerializer])
@pytest.mark.parametrize(
    "field,value",
    [
        ("telefono", ""),
        ("telefono", "123456789"),
        ("telefono", "12345678901"),
        ("telefono", "+573001234567"),
        ("telefono", "300 1234567"),
        ("telefono", "3001234567 "),
        ("telefono_contacto", "123456789"),
        ("telefono_contacto", "12345678901"),
        ("telefono_contacto", "+573001234567"),
        ("nombre_contacto", ""),
        ("telefono_contacto", ""),
        ("nombres", " "),
        ("correo", "invalido"),
        ("correo", "a" * 245 + "@example.com"),
        ("tipo_documento", "INVALIDO"),
        ("genero", "INVALIDO"),
        ("fecha_nacimiento", "2026-02-30"),
        ("fecha_nacimiento", (date.today() + timedelta(days=2)).isoformat()),
        ("documento", "x" * 31),
        ("nombres", "x" * 81),
        ("apellidos", "x" * 81),
        ("telefono", "x" * 31),
        ("nombre_contacto", "x" * 101),
        ("telefono_contacto", "x" * 31),
    ],
)
def test_nested_passenger_error(serializer, field, value):
    data = serializer(
        data={
            "vuelo_id": 1,
            "clase": "ECONOMICA",
            **({"accepted_total": "1.00"} if serializer == ComprarTiquetesSerializer else {}),
            "viajeros": [VALID, {**VALID, field: value}],
        }
    )
    assert not data.is_valid()
    assert 0 not in data.errors["viajeros"]
    assert field in data.errors["viajeros"][1]


@pytest.mark.django_db
@pytest.mark.parametrize("serializer", [CrearReservaSerializer, ComprarTiquetesSerializer])
def test_accepts_emergency_contact_for_each_passenger(serializer):
    data = serializer(
        data={
            "vuelo_id": 1,
            "clase": "ECONOMICA",
            **({"accepted_total": "1.00"} if serializer == ComprarTiquetesSerializer else {}),
            "viajeros": [VALID, {**VALID, "documento": "REGRESION-002"}],
        }
    )
    assert data.is_valid(), data.errors
    assert all(
        v["nombre_contacto"] and v["telefono_contacto"] for v in data.validated_data["viajeros"]
    )
