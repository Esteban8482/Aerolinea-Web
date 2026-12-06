"""Shared semantic validation for HTTP, models and domain services."""

import re
import unicodedata
from datetime import date

from django.core.exceptions import ValidationError
from django.utils import timezone


def age_at(born, on):
    return on.year - born.year - ((on.month, on.day) < (born.month, born.day))


def birth_date(value, *, minimum=0, on=None):
    try:
        born = date.fromisoformat(value) if isinstance(value, str) else value
        today = on or timezone.localdate()
        if not isinstance(born, date) or born > today or not minimum <= age_at(born, today) <= 120:
            raise ValueError
        return born
    except (TypeError, ValueError):
        raise ValidationError(
            f"Indica una fecha de nacimiento válida y una edad entre {minimum} y 120 años."
        ) from None


def clean_text(value, *, optional=False):
    if not isinstance(value, str) or any(unicodedata.category(c).startswith("C") for c in value):
        raise ValidationError("El texto contiene caracteres no admitidos.")
    value = " ".join(value.split())
    if not value and not optional:
        raise ValidationError("Este dato es obligatorio.")
    return value


def personal_name(value, *, optional=False):
    value = clean_text(value, optional=optional)
    if value and not any(c.isalpha() for c in value):
        raise ValidationError("Indica un nombre válido con letras.")
    return value


def phone_number(value, *, optional=False):
    value = clean_text(value, optional=optional)
    if not value and optional:
        return value
    if not re.fullmatch(r"\+?[0-9() .-]+", value) or not 7 <= sum(c.isdigit() for c in value) <= 15:
        raise ValidationError(
            "Indica un teléfono válido con entre 7 y 15 dígitos y formato internacional opcional."
        )
    return value


def document_id(value, *, optional=False):
    value = unicodedata.normalize("NFKC", clean_text(value, optional=optional)).upper()
    if value and (
        not any(c.isalnum() for c in value) or not all(c.isalnum() or c in " -./" for c in value)
    ):
        raise ValidationError("Indica un documento alfanumérico válido.")
    return value


def traveler_data(data):
    data = dict(data)
    errors = {}
    validators = {
        "fecha_nacimiento": birth_date,
        "nombres": personal_name,
        "apellidos": personal_name,
        "nombre_contacto": personal_name,
        "telefono": phone_number,
        "telefono_contacto": phone_number,
        "documento": document_id,
    }
    for field, validator in validators.items():
        try:
            data[field] = validator(data.get(field, ""))
        except ValidationError as exc:
            errors[field] = exc.messages
    if errors:
        raise ValidationError(errors)
    return data


def clean_model_values(model, values):
    """Recheck normalized values against existing field bounds, without database queries."""
    cleaned = {}
    errors = {}
    for name, value in values.items():
        try:
            cleaned[name] = model._meta.get_field(name).clean(value, None)
        except ValidationError as exc:
            errors[name] = exc.messages
    if errors:
        raise ValidationError(errors)
    return cleaned
