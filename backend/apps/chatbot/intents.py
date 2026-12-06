"""Bounded, token-aware Spanish rules. More specific rules precede general rules."""

import re
from difflib import get_close_matches

from apps.reference.catalogue import normalized


def normalize(text):
    text = normalized(text[:500])
    return " ".join(re.sub(r"[^a-z0-9/\-]+", " ", text).split())


RULES = {
    "restart": r"reiniciar|reinicia|empezar de nuevo|borrar conversacion",
    "goodbye": r"adios|hasta luego|chao",
    "modify_search": (
        "mejor|cambia (?:el destino|la fecha|el origen|la clase|los pasajeros)|cambiar (?:destino"
        "|origen|fecha)|corrige|prefiero|que sea|no el"
    ),
    "password_recovery": (
        "recuperar (?:mi )?(?:clave|contrasena)|olvide (?:mi )?(?:clave|contrasena)"
    ),
    "email_verification": r"verificar (?:mi )?correo|verificacion|confirmar correo",
    "cancel_reservation": r"cancelar (?:mi |la )?reserva|anular reserva",
    "flight_cancellation": r"aerolinea cancelo|cancelaron (?:mi |el )?vuelo|vuelo cancelado",
    "cancel_purchase": (
        "cancelar (?:mi |la )?compra|cancelar (?:mis |los )?(?:tiquetes|boletos)|anular compra"
    ),
    "wallet_withdrawal": r"retirar|retiro|sacar (?:mi )?(?:dinero|saldo)",
    "wallet_deposit": r"recarga|recargar|depositar|deposito|agregar saldo",
    "boarding_pass": r"pasabordo|pase de abordar|tarjeta de embarque",
    "change_seat": r"(?:cambiar|cambio|elegir) (?:mi |de |la )?(?:silla|asiento|puesto)",
    "refund": r"reembolso|devolucion|devolver (?:mi )?dinero",
    "relocation": r"reubicacion|reubicar|reacomodacion",
    "rescheduling": r"reprogramacion|reprogramar|cambio de horario",
    "checkin": r"check in|check-in|registrarme para volar",
    "payment_methods": r"medio(?:s)? de pago|metodo(?:s)? de pago|tarjeta(?:s)?",
    "support": r"asesor|soporte|administrador|hablar con alguien",
    "history": r"historial|mis viajes|mis compras",
    "recommendations": r"recomendaciones|recomienda|sugerencias de vuelos",
    "registration": r"registrarme|registro|crear (?:una )?cuenta",
    "promotions": r"promocion(?:es)?|ofertas|descuentos",
    "browse_destinations": r"destinos|catalogo|a donde vuelan|ciudades disponibles",
    "reserve_tickets": r"reservar|reserva|apartado|apartar",
    "purchase_tickets": r"comprar|comprame|adquirir|pagar|paga",
    "wallet": r"billetera|saldo",
    "search_flights": (
        "vuelo(?:s)?|viajar|viaje|viajo|tiquete(?:s)?|boleto(?:s)?|pasaje(?:s)?|quiero ir"
    ),
    "help": r"ayuda|que puedes hacer",
    "greeting": r"hola|buenas|buenos dias|buenas tardes",
}


def classify(text):
    text = normalize(text)
    # Only correct a tiny vocabulary, never arbitrary words or cities here.
    words = text.split()
    exact = any(re.search(r"\b(?:" + pattern + r")\b", text) for pattern in RULES.values())
    for i, word in enumerate(words):
        if exact:
            break
        if word in {"cancelar", "vuelos", "viajar", "reservar", "comprar"} or len(word) < 6:
            continue
        match = get_close_matches(
            word, ["vuelos", "viajar", "reservar", "comprar"], n=1, cutoff=0.88
        )
        if match:
            words[i] = match[0]
    text = " ".join(words)
    hits = [key for key, pattern in RULES.items() if re.search(r"\b(?:" + pattern + r")\b", text)]
    if not hits:
        return "unknown"
    if hits[0] in {"restart", "goodbye", "modify_search"}:
        return hits[0]
    # Separate explicit requests for two services need a choice, rather than guessing.
    if (
        re.search(r"\b(?:o|o bien)\b", text)
        and len(set(hits) - {"search_flights", "wallet", "help", "greeting"}) > 1
    ):
        return "unknown"
    return hits[0]
