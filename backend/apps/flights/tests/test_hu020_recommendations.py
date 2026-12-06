from datetime import date, time, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.flights.catalogo import cargar_catalogo
from apps.flights.models import Ciudad, Vuelo
from apps.flights.operations import complete_flight, create_promotion
from apps.flights.services import cancelar_vuelo, programar_vuelo
from apps.sales.services import comprar_tiquetes
from apps.users.models import User
from apps.wallets.models import Wallet
from apps.wallets.services import depositar

pytestmark = pytest.mark.django_db


@pytest.fixture
def rec_env(db):
    cargar_catalogo()
    admin = User.objects.create_user(
        email="admin.rec@example.invalid",
        password="ClaveAdminSegura2026!",
        role=User.Role.ADMINISTRADOR,
        is_email_verified=True,
        first_name="Admin",
        last_name="Rec",
    )
    root = User.objects.create_root(root_id="root_rec", password="ClaveRootSegura2026!")
    cliente = User.objects.create_user(
        email="cliente.rec@example.invalid",
        password="ClaveClienteSegura2026!",
        role=User.Role.CLIENTE,
        is_email_verified=True,
        username="cliente_rec",
        first_name="Andrés",
        last_name="Pineda",
        document_type="CC",
        document_number="1088555111",
        birth_date="1990-09-12",
        birth_place="Pereira",
        gender="M",
    )
    wallet = Wallet.objects.create(user=cliente)
    depositar(wallet.pk, Decimal("5000000.00"), "Saldo inicial")
    return admin, root, cliente


def test_hu020_control_acceso_exclusivo_rol_cliente(rec_env):
    admin, root, cliente = rec_env

    # Visitante denegado
    anon = APIClient()
    assert anon.get("/api/v1/flights/recommendations/").status_code in (401, 403)

    # Administrador denegado
    api_admin = APIClient()
    api_admin.force_authenticate(user=admin)
    assert api_admin.get("/api/v1/flights/recommendations/").status_code == 403

    # ROOT denegado
    api_root = APIClient()
    api_root.force_authenticate(user=root)
    assert api_root.get("/api/v1/flights/recommendations/").status_code == 403

    # Cliente permitido
    api_client = APIClient()
    api_client.force_authenticate(user=cliente)
    assert api_client.get("/api/v1/flights/recommendations/").status_code == 200


def test_hu020_fallback_sin_historial_actualizacion_dinamica_y_retiro_inactivos(rec_env):
    admin, _, cliente = rec_env
    bogota = Ciudad.objects.get(nombre="Bogotá")
    pereira = Ciudad.objects.get(nombre="Pereira")
    cartagena = Ciudad.objects.get(nombre="Cartagena")
    madrid = Ciudad.objects.get(nombre="Madrid")

    vuelo_bog_pei = programar_vuelo(
        origen_id=bogota.pk,
        destino_id=pereira.pk,
        fecha_salida=date.today() + timedelta(days=4),
        hora_salida=time(8, 30),
        costo_persona_economica=Decimal("160000.00"),
        costo_persona_primera=Decimal("240000.00"),
        actor=admin,
    )
    vuelo_pei_ctg = programar_vuelo(
        origen_id=pereira.pk,
        destino_id=cartagena.pk,
        fecha_salida=date.today() + timedelta(days=5),
        hora_salida=time(13, 0),
        costo_persona_economica=Decimal("210000.00"),
        costo_persona_primera=Decimal("320000.00"),
        actor=admin,
    )
    vuelo_bog_mad = programar_vuelo(
        origen_id=bogota.pk,
        destino_id=madrid.pk,
        fecha_salida=date.today() + timedelta(days=9),
        hora_salida=time(21, 0),
        costo_persona_economica=Decimal("1400000.00"),
        costo_persona_primera=Decimal("2200000.00"),
        actor=admin,
    )
    now = timezone.now()
    create_promotion(
        actor=admin,
        flight_id=vuelo_bog_mad.pk,
        clase="ECONOMICA",
        price=Decimal("1150000.00"),
        starts_at=now - timedelta(minutes=5),
        ends_at=now + timedelta(days=3),
    )

    api = APIClient()
    api.force_authenticate(user=cliente)

    # 1. Sin historial: presenta promociones vigentes y vuelos recientes (RF-REC-06)
    cold = api.get("/api/v1/flights/recommendations/").json()
    assert len(cold) == 3
    assert cold[0]["id"] == vuelo_bog_mad.pk
    assert cold[0]["fuente_recomendacion"] == "RECIENTES"
    for item in cold:
        for required_field in (
            "origen",
            "destino",
            "fecha_salida",
            "hora_salida",
            "precio_por_persona",
        ):
            assert required_field in item

    # 2. Tras buscar Pereira -> Cartagena, la recomendación se actualiza de inmediato (RF-REC-07)
    search_res = api.post(
        "/api/v1/flights/search/",
        {
            "origen_id": pereira.pk,
            "destino_id": cartagena.pk,
            "fecha_salida": str(date.today() + timedelta(days=5)),
            "pasajeros": 1,
        },
        format="json",
    )
    assert search_res.status_code == 200

    after_search = api.get("/api/v1/flights/recommendations/").json()
    assert after_search[0]["id"] == vuelo_pei_ctg.pk
    assert after_search[0]["fuente_recomendacion"] == "HISTORIAL"
    assert "Cartagena" in after_search[0]["motivo"]

    # 3. Tras comprar en Bogotá -> Pereira, nuevo vuelo futuro en esa
    #  ruta sube por historial de compras
    comprar_tiquetes(
        cliente=cliente,
        accepted_total=Decimal("160000.00"),
        vuelo_id=vuelo_bog_pei.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=[
            {
                "documento": "1088555111",
                "tipo_documento": "CC",
                "nombres": "Andrés",
                "apellidos": "Pineda",
                "fecha_nacimiento": "1990-09-12",
                "genero": "M",
                "telefono": "3101112233",
                "correo": "cliente.rec@example.invalid",
                "nombre_contacto": "Contacto",
                "telefono_contacto": "3109998877",
            }
        ],
    )
    vuelo_bog_pei_2 = programar_vuelo(
        origen_id=bogota.pk,
        destino_id=pereira.pk,
        fecha_salida=date.today() + timedelta(days=6),
        hora_salida=time(16, 0),
        costo_persona_economica=Decimal("165000.00"),
        costo_persona_primera=Decimal("250000.00"),
        actor=admin,
    )
    after_buy = api.get("/api/v1/flights/recommendations/").json()
    top_ids = [r["id"] for r in after_buy[:2]]
    assert vuelo_bog_pei_2.pk in top_ids

    # 4. Criterio 3: Un vuelo recomendado que se cancela o ya se realizó se retira del panel
    cancelar_vuelo(vuelo_id=vuelo_pei_ctg.pk, motivo="Mantenimiento", actor=admin)
    past = now - timedelta(hours=10)
    Vuelo.objects.filter(pk=vuelo_bog_mad.pk).update(
        salida_utc=past, llegada_utc=past + timedelta(hours=9)
    )
    complete_flight(admin, vuelo_bog_mad.pk)

    remaining_ids = [r["id"] for r in api.get("/api/v1/flights/recommendations/").json()]
    assert vuelo_pei_ctg.pk not in remaining_ids
    assert vuelo_bog_mad.pk not in remaining_ids
