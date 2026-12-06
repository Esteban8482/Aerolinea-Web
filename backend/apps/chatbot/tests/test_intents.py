import pytest

from apps.chatbot.intents import classify


@pytest.mark.parametrize(
    "text,intent",
    [
        ("¡HÓLA!", "greeting"),
        ("ayuda", "help"),
        ("Quiero viajar", "search_flights"),
        ("destinos", "browse_destinations"),
        ("reservar tiquetes", "reserve_tickets"),
        ("comprar pasajes", "purchase_tickets"),
        ("promociones", "promotions"),
        ("check-in", "checkin"),
        ("Necesito mi pasabordo", "boarding_pass"),
        ("cambiar mi silla", "change_seat"),
        ("cancelar mi reserva", "cancel_reservation"),
        ("cancelar mi compra", "cancel_purchase"),
        ("cancelaron mi vuelo", "flight_cancellation"),
        ("reprogramar", "rescheduling"),
        ("devolución", "refund"),
        ("reubicación", "relocation"),
        ("saldo", "wallet"),
        ("recargar mi billetera", "wallet_deposit"),
        ("retirar mi saldo", "wallet_withdrawal"),
        ("medios de pago", "payment_methods"),
        ("mis viajes", "history"),
        ("recomendaciones", "recommendations"),
        ("crear cuenta", "registration"),
        ("verificar mi correo", "email_verification"),
        ("olvidé mi contraseña", "password_recovery"),
        ("asesor", "support"),
        ("mejor desde Medellín", "modify_search"),
        ("reiniciar vuelos", "restart"),
        ("chao", "goodbye"),
        ("pintar dinosaurios", "unknown"),
        ("reservar o comprar", "unknown"),
        ("vueloss", "search_flights"),
        ("resaltos", "unknown"),
    ],
)
def test_classify(text, intent):
    assert classify(text) == intent
