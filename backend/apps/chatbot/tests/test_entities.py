from datetime import date

import pytest

from apps.chatbot.entities import extract, parse_date, resolve_city


@pytest.mark.parametrize(
    "text,expected",
    [
        ("2028-02-29", "2028-02-29"),
        ("15/12/2026", "2026-12-15"),
        ("15 de diciembre de 2026", "2026-12-15"),
        ("1 de enero", "2027-01-01"),
        ("29 de febrero", "2028-02-29"),
        ("hoy", "2026-12-05"),
        ("mañana", "2026-12-06"),
        ("pasado mañana", "2026-12-07"),
        ("en 3 días", "2026-12-08"),
        ("el próximo lunes", "2026-12-07"),
    ],
)
def test_dates(text, expected):
    assert parse_date(text, date(2026, 12, 5)) == expected


@pytest.mark.parametrize(
    "text", ["2026-02-29", "31/04/2027", "ayer", "2025-01-01", "31 de febrero"]
)
def test_invalid_dates(text):
    with pytest.raises(ValueError):
        parse_date(text, date(2026, 12, 5))


@pytest.mark.parametrize(
    "text",
    ["De Pereira a Bogotá", "Quiero ir a Bogotá desde Pereira", "viajar de Pereira hacia Bogota"],
)
def test_cities(text, catalogue):
    values, errors, _ = extract(text, catalogue)
    assert not errors
    assert values["origen_id"] == next(c.pk for c in catalogue if c.nombre == "Pereira")
    assert values["destino_id"] == next(c.pk for c in catalogue if c.nombre == "Bogotá")


def test_resolution(catalogue):
    assert resolve_city("Bogotá Colombia", catalogue)[0].nombre == "Bogotá"
    assert resolve_city("Bogotaa", catalogue)[0].nombre == "Bogotá"
    assert not resolve_city("Tokio", catalogue)


@pytest.mark.parametrize(
    "text,count",
    [
        ("1 pasajero", 1),
        ("dos personas", 2),
        ("somos tres", 3),
        ("para cuatro viajeros", 4),
        ("cinco pasajeros", 5),
        ("viajo solo", 1),
    ],
)
def test_passengers(text, count):
    assert extract(text, [])[0]["pasajeros"] == count


@pytest.mark.parametrize("text", ["0 personas", "-2 personas", "6 personas", "2/5 personas"])
def test_invalid_passengers(text):
    assert "pasajeros" in extract(text, [])[1]


@pytest.mark.parametrize(
    "text,value",
    [("turista", "ECONOMICA"), ("primera clase", "PRIMERA_CLASE"), ("cualquier clase", None)],
)
def test_cabin(text, value):
    assert extract(text, [])[0]["clase"] == value


def test_unsupported_cabin():
    assert "clase" in extract("premium economy", [])[1]
