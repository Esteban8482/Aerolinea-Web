"""Standard-library entity parsing; ambiguity remains explicit."""

import re
from datetime import date, timedelta
from difflib import SequenceMatcher
from zoneinfo import ZoneInfo

from django.utils import timezone

from .intents import normalize

MONTHS = (
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre"
).split()
NUMBERS = {
    "un": 1,
    "uno": 1,
    "una": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "cero": 0,
}
DATE_PATTERN = (
    r"\d{4}-\d{1,2}-\d{1,2}|\d{1,2}/\d{1,2}/\d{4}|\d{1,2} de (?:"
    + "|".join(MONTHS)
    + (
        ")(?: de \\d{4})?|pasado manana|manana|hoy|en \\d{1,3} dias|(?:el )?"
        "proximo (?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)"
    )
)


def today_for(city=None):
    return (
        timezone.now().astimezone(ZoneInfo(city.zona_horaria if city else "America/Bogota")).date()
    )


def parse_date(value, today):
    value = normalize(value)
    try:
        if re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", value):
            result = date.fromisoformat(value)
        elif re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", value):
            d, m, y = map(int, value.split("/"))
            result = date(y, m, d)
        elif value in {"hoy", "manana", "pasado manana"}:
            result = today + timedelta(days={"hoy": 0, "manana": 1, "pasado manana": 2}[value])
        elif re.fullmatch(r"en \d{1,3} dias", value):
            result = today + timedelta(days=int(value.split()[1]))
        elif "proximo" in value:
            weekday = "lunes martes miercoles jueves viernes sabado domingo".split().index(
                value.split()[-1]
            )
            result = today + timedelta(days=(weekday - today.weekday()) % 7 or 7)
        else:
            match = re.fullmatch(r"(\d{1,2}) de (\w+)(?: de (\d{4}))?", value)
            if not match:
                raise ValueError
            d, month, year = match.groups()
            m = MONTHS.index(month) + 1
            if year:
                result = date(int(year), m, int(d))
            else:
                result = None
                for y in range(today.year, today.year + 9):
                    try:
                        candidate = date(y, m, int(d))
                    except ValueError:
                        continue
                    if candidate >= today:
                        result = candidate
                        break
                if result is None:
                    raise ValueError
        if result < today:
            raise ValueError
        return result.isoformat()
    except (ValueError, OverflowError):
        raise ValueError("Indica una fecha válida que no esté en el pasado.") from None


def resolve_city(value, catalogue):
    value = normalize(value)
    aliases = {"bta": "bogota", "med": "medellin", "nyc": "nueva york"}
    value = aliases.get(value, value)
    exact = [
        c
        for c in catalogue
        if value
        in {
            normalize(c.nombre),
            normalize(
                c.nombre + " " + (c.locality.country.name if c.locality_id else c.codigo_pais)
            ),
            normalize(c.nombre + " " + c.codigo_pais),
        }
    ]
    if exact:
        return exact
    scores = sorted(
        [(SequenceMatcher(None, value, normalize(c.nombre)).ratio(), c) for c in catalogue],
        key=lambda pair: pair[0],
        reverse=True,
    )
    if (
        scores
        and scores[0][0] >= 0.88
        and (len(scores) == 1 or scores[0][0] - scores[1][0] >= 0.12)
    ):
        return [scores[0][1]]
    return [c for score, c in scores[:5] if score >= 0.64]


def extract(text, catalogue, pending=None, today=None):
    text = normalize(text)
    values = {}
    errors = {}
    choices = {}
    today = today or today_for()
    # Stop at prepositions, dates and commercial slots, regardless of sentence order.
    boundary = (
        "(?=\\s+(?:o|mejor|pero|a|hacia|desde|de|el|para|en|solo|ida|somos|con|regreso|v"
        "uelta|dos|tres|cuatro|cinco|\\d)\\b|$)"
    )
    for field, pattern in [
        (
            "origen_id",
            r"\b(?:desde|de)\s+(?!(?:regreso|salida|vuelta|clase|primera|economica|"
            + "|".join(MONTHS)
            + r")\b)",
        ),
        ("destino_id", r"\b(?:hacia|destino a|a)\s+"),
    ]:
        match = re.search(pattern + r"([a-z]+(?:\s+[a-z]+){0,4}?)" + boundary, text)
        candidate = match.group(1) if match else None
        explicit = list(re.finditer(pattern + r"([a-z]+(?:\s+[a-z]+){0,4}?)" + boundary, text))[:4]
        resolved = [resolve_city(item.group(1), catalogue) for item in explicit]
        explicit_ids = {items[0].pk for items in resolved if len(items) == 1}
        if len(explicit_ids) > 1:
            errors[field] = "Indicaste ciudades diferentes para el mismo campo. ¿Cuál deseas usar?"
            choices[field] = [city for city in catalogue if city.pk in explicit_ids][:5]
            continue
        if (
            pending == field
            and candidate is None
            and not re.search(r"\d|\b(?:clase|personas|manana|ida)\b", text)
        ):
            candidate = text
        if candidate:
            results = resolve_city(candidate, catalogue)
            qualified = (
                {
                    normalize(results[0].nombre),
                    normalize(results[0].nombre + " " + results[0].codigo_pais),
                    normalize(
                        results[0].nombre
                        + " "
                        + (results[0].locality.country.name if results[0].locality_id else "")
                    ),
                }
                if results
                else set()
            )
            confident = bool(results) and (
                normalize(candidate) in qualified
                or normalize(candidate) in {"bta", "med", "nyc"}
                or SequenceMatcher(None, normalize(candidate), normalize(results[0].nombre)).ratio()
                >= 0.88
            )
            if len(results) == 1 and confident:
                values[field] = results[0].pk
            elif results:
                choices[field] = results
                errors[field] = "Selecciona la ciudad que deseas."
            else:
                errors[field] = (
                    "Esa ciudad no tiene cobertura. Selecciona otra ciudad o usa la bú"
                    "squeda de vuelos."
                )
    if re.search(r"\b(?:ida y (?:vuelta|regreso|retorno)|regreso|vuelta)\b", text):
        values["tipo_trayecto"] = "COMPLETO"
    if re.search(r"\b(?:solo ida|unico|una via)\b", text):
        values["tipo_trayecto"] = "UNICO"
    dates = list(re.finditer(DATE_PATTERN, text))[:2]
    for i, match in enumerate(dates):
        prefix = text[max(0, match.start() - 30) : match.start()]
        field = (
            "fecha_regreso"
            if i
            or re.search(r"\b(?:regreso|vuelta|retorno)\b", prefix)
            or pending == "fecha_regreso"
            else "fecha_salida"
        )
        try:
            values[field] = parse_date(match.group(), today)
        except ValueError as exc:
            errors[field] = str(exc)
    if re.search(r"proxima semana|fin de mes|vacaciones|proximo mes", text):
        errors[pending if pending in {"fecha_salida", "fecha_regreso"} else "fecha_salida"] = (
            "Necesito una fecha exacta, por ejemplo 15/12/2027."
        )
    if "fecha_regreso" in values and values.get("tipo_trayecto") != "UNICO":
        values["tipo_trayecto"] = "COMPLETO"
    match = re.search(
        (
            "\\b(?:somos|para)\\s+(-?\\d+(?:[ /]\\d+)?|\\w+)|(?<!\\w)(-?\\d+(?:[ /]\\d"
            "+)?|un|uno|una|dos|tres|cuatro|cinco|seis|cero)\\s+(?:pasajeros?|p"
            "ersonas?|viajeros?)\\b"
        ),
        text,
    )
    count = (
        (match.group(1) or match.group(2)) if match else text if pending == "pasajeros" else None
    )
    if re.search(r"\bviajo solo\b", text):
        count = "1"
    if count is not None:
        count = NUMBERS.get(count, count)
        if str(count).isdigit() and 1 <= int(count) <= 5:
            values["pasajeros"] = int(count)
        else:
            errors["pasajeros"] = "Indica entre uno y cinco pasajeros, con un número entero."
    if re.search(r"\b(?:business|premium|ejecutiva)\b", text):
        errors["clase"] = "Tenemos económica y primera clase. ¿Cuál prefieres?"
    elif re.search(r"\b(?:primera|primera clase)\b", text):
        values["clase"] = "PRIMERA_CLASE"
    elif re.search(r"\b(?:economica|economico|turista)\b", text):
        values["clase"] = "ECONOMICA"
    elif re.search(r"\b(?:cualquier clase|sin preferencia|sin restriccion)\b", text):
        values["clase"] = None
    if re.search(r"\b(?:economica|turista)\b", text) and re.search(r"\bprimera(?: clase)?\b", text):
        values.pop("clase", None)
        errors["clase"] = "Indicaste dos clases. Elige económica, primera clase o cualquier clase."
    if re.search(r"\bsolo ida\b", text) and re.search(
        r"\bida y (?:vuelta|regreso|retorno)\b", text
    ):
        values.pop("tipo_trayecto", None)
        errors["tipo_trayecto"] = "Indicaste dos tipos de trayecto. ¿Solo ida o ida y regreso?"
    return values, errors, choices
