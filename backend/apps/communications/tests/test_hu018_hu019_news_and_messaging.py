from datetime import date, time, timedelta
from decimal import Decimal

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework.test import APIClient

from apps.communications.models import Conversation, MessageReplyNotification
from apps.communications.services import process_message_notifications
from apps.flights.catalogo import cargar_catalogo
from apps.flights.models import Ciudad, Vuelo
from apps.flights.operations import complete_flight, create_promotion
from apps.flights.services import cancelar_vuelo, programar_vuelo
from apps.sales.models import JourneyNotification
from apps.users.models import User
from apps.wallets.models import Wallet

pytestmark = pytest.mark.django_db


@pytest.fixture
def base_setup(db):
    cargar_catalogo()
    admin = User.objects.create_user(
        email="admin.comm@example.invalid",
        password="ClaveAdminSegura2026!",
        role=User.Role.ADMINISTRADOR,
        is_email_verified=True,
        first_name="Elena",
        last_name="Operaciones",
    )
    cliente_suscrito = User.objects.create_user(
        email="suscrito.news@example.invalid",
        password="ClaveClienteSegura2026!",
        role=User.Role.CLIENTE,
        is_email_verified=True,
        suscrito_noticias_en=timezone.now(),
        username="cliente_suscrito",
        first_name="Camila",
        last_name="Vargas",
        document_type="CC",
        document_number="1099111222",
        birth_date="1994-02-10",
        birth_place="Bogotá",
        gender="F",
    )
    Wallet.objects.create(user=cliente_suscrito)

    cliente_no_suscrito = User.objects.create_user(
        email="nosuscrito.news@example.invalid",
        password="ClaveClienteSegura2026!",
        role=User.Role.CLIENTE,
        is_email_verified=True,
        suscrito_noticias_en=None,
        username="cliente_libre",
        first_name="Mateo",
        last_name="Díaz",
        document_type="CC",
        document_number="1099333444",
        birth_date="1993-07-22",
        birth_place="Cali",
        gender="M",
    )
    Wallet.objects.create(user=cliente_no_suscrito)
    return admin, cliente_suscrito, cliente_no_suscrito


def test_hu018_noticias_promociones_suscriptores_y_retiro_al_cancelar_o_realizar(base_setup):
    admin, suscrito, no_suscrito = base_setup
    anon = APIClient()

    # Estado vacío inicial explícito
    empty_res = anon.get("/api/v1/sales/flight-news/")
    assert empty_res.status_code == 200
    assert empty_res.json()["results"] == []

    # Programar ida Bogotá -> Madrid y regreso internacional Madrid -> Bogotá (DEC-30 / P-06)
    bogota = Ciudad.objects.get(nombre="Bogotá")
    madrid = Ciudad.objects.get(nombre="Madrid")
    vuelo_ida = programar_vuelo(
        origen_id=bogota.pk,
        destino_id=madrid.pk,
        fecha_salida=date.today() + timedelta(days=7),
        hora_salida=time(20, 0),
        costo_persona_economica=Decimal("1500000.00"),
        costo_persona_primera=Decimal("2400000.00"),
        actor=admin,
    )
    vuelo_regreso = programar_vuelo(
        origen_id=madrid.pk,
        destino_id=bogota.pk,
        fecha_salida=date.today() + timedelta(days=14),
        hora_salida=time(11, 0),
        costo_persona_economica=Decimal("1550000.00"),
        costo_persona_primera=Decimal("2450000.00"),
        actor=admin,
    )
    assert vuelo_regreso.tipo_vuelo == "INTERNACIONAL"

    # Crear promoción vigente sobre vuelo_ida
    now = timezone.now()
    promo = create_promotion(
        actor=admin,
        flight_id=vuelo_ida.pk,
        clase="ECONOMICA",
        price=Decimal("1190000.00"),
        starts_at=now - timedelta(minutes=5),
        ends_at=now + timedelta(days=2),
    )

    # Solo el usuario suscrito recibe notificación en outbox de la promoción
    assert JourneyNotification.objects.filter(recipient=suscrito.email).exists()
    assert not JourneyNotification.objects.filter(recipient=no_suscrito.email).exists()

    # Consultar noticias vigentes y filtro de promociones
    news_res = anon.get("/api/v1/sales/flight-news/")
    assert news_res.status_code == 200
    results = news_res.json()["results"]
    assert len(results) == 3
    promo_item = next(r for r in results if r["es_promocion"])
    assert promo_item["promocion_precio"] == str(promo.price)
    assert promo_item["vuelo_detalle"]["codigo_vuelo"] == vuelo_ida.codigo_vuelo
    assert promo_item["imagen_url"].endswith(".svg")

    only_promos = anon.get("/api/v1/sales/flight-news/?categoria=PROMOCIONES").json()["results"]
    assert len(only_promos) == 1

    # Si el vuelo se cancela, sus noticias y promociones dejan de presentarse (HU-018)
    cancelar_vuelo(vuelo_id=vuelo_ida.pk, motivo="Ajuste operacional", actor=admin)
    after_cancel = anon.get("/api/v1/sales/flight-news/").json()["results"]
    assert all(r["vuelo"] != vuelo_ida.pk for r in after_cancel)

    # Si un vuelo ya sucedió y pasa a REALIZADO, también deja de presentarse
    past_out = now - timedelta(hours=12)
    Vuelo.objects.filter(pk=vuelo_regreso.pk).update(
        salida_utc=past_out, llegada_utc=past_out + timedelta(hours=10)
    )
    complete_flight(admin, vuelo_regreso.pk)
    after_completed = anon.get("/api/v1/sales/flight-news/").json()["results"]
    assert after_completed == []


@pytest.mark.django_db(transaction=True)
def test_hu019_mensajeria_hilo_permisos_aislamiento_y_notificacion_respuesta(base_setup):
    admin, cliente_a, cliente_b = base_setup

    # Criterio 4: Visitante no autenticado NO puede enviar ni consultar mensajes
    anon = APIClient()
    assert anon.get("/api/v1/communications/conversations/").status_code in (401, 403)
    assert anon.post(
        "/api/v1/communications/conversations/",
        {"asunto": "Hola", "contenido": "Soy visitante"},
        format="json",
    ).status_code in (401, 403)

    # Criterio 1: Cliente autenticado envía consulta y queda disponible para administradores
    api_a = APIClient()
    api_a.force_authenticate(user=cliente_a)
    created = api_a.post(
        "/api/v1/communications/conversations/",
        {
            "asunto": "Duda sobre equipaje en ruta internacional",
            "contenido": "Buenas tardes, ¿cuántas maletas incluye primera clase?",
        },
        format="json",
    )
    assert created.status_code == 201
    conv_id = created.json()["id"]
    assert created.json()["estado"] == "ABIERTA"
    assert len(created.json()["mensajes"]) == 1

    # Aislamiento de propiedad: Cliente B no puede leer ni responder el hilo de Cliente A
    api_b = APIClient()
    api_b.force_authenticate(user=cliente_b)
    assert api_b.get(f"/api/v1/communications/conversations/{conv_id}/").status_code == 404
    assert (
        api_b.post(
            f"/api/v1/communications/conversations/{conv_id}/messages/",
            {"contenido": "Intrusión"},
            format="json",
        ).status_code
        == 404
    )

    # Administrador lista la conversación abierta y envía respuesta
    api_admin = APIClient()
    api_admin.force_authenticate(user=admin)
    admin_list = api_admin.get("/api/v1/communications/conversations/?estado=ABIERTA")
    assert admin_list.status_code == 200
    assert any(c["id"] == conv_id and c["mensajes_sin_leer"] == 1 for c in admin_list.json())

    reply = api_admin.post(
        f"/api/v1/communications/conversations/{conv_id}/messages/",
        {"contenido": "Hola Camila, primera clase incluye dos maletas de bodega."},
        format="json",
    )
    assert reply.status_code == 201
    assert reply.json()["es_administrador"] is True

    # Criterio 3: El usuario es notificado cuando el administrador responde
    assert MessageReplyNotification.objects.filter(recipient=cliente_a.email).count() == 1
    sent, failed = process_message_notifications()
    assert (sent, failed) == (1, 0)
    assert any("primera clase incluye dos maletas" in m.body for m in mail.outbox)

    # Criterio 2: El hilo conserva mensajes enviados y recibidos con fecha y marca lectura
    thread_res = api_a.get(f"/api/v1/communications/conversations/{conv_id}/")
    assert thread_res.status_code == 200
    thread_data = thread_res.json()
    assert thread_data["estado"] == "RESPONDIDA"
    assert len(thread_data["mensajes"]) == 2
    assert thread_data["mensajes"][0]["es_administrador"] is False
    assert thread_data["mensajes"][1]["es_administrador"] is True
    assert thread_data["mensajes"][0]["enviado_en"] <= thread_data["mensajes"][1]["enviado_en"]
    assert Conversation.objects.get(pk=conv_id).mensajes.filter(leido_en__isnull=True).count() == 1
