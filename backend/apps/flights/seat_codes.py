"""Passenger identity for the two fixed cabins; no persisted data or allocation rules."""

from .models import ClaseTiquete, TipoVuelo


def seat_code(flight_type: str, number: int, cabin: str) -> str:
    if flight_type == TipoVuelo.NACIONAL:
        total, boundary, economy_row = 150, 25, 8
        first_letters, economy_letters = "ACDF", "ABCDEF"
    elif flight_type == TipoVuelo.INTERNACIONAL:
        total, boundary, economy_row = 250, 50, 10
        first_letters, economy_letters = "ACDGHK", "ABCDEGHJK"
    else:
        raise ValueError("Configuración de cabina no reconocida.")
    if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= total:
        raise ValueError("Número de silla fuera de la configuración de cabina.")
    expected = ClaseTiquete.PRIMERA_CLASE if number <= boundary else ClaseTiquete.ECONOMICA
    if cabin != expected:
        raise ValueError("La silla no corresponde a su sección de cabina.")
    if number <= boundary:
        index, start, letters = number - 1, 1, first_letters
    else:
        index, start, letters = number - boundary - 1, economy_row, economy_letters
    return f"{start + index // len(letters)}{letters[index % len(letters)]}"
