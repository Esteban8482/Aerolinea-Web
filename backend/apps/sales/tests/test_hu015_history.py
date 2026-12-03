from datetime import date, time, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.flights.models import Ciudad
from apps.flights.services import programar_vuelo
from apps.sales.checkin import confirm_checkin
from apps.sales.models import EstadoReserva, Reserva
from apps.sales.services import cancelar_compra, comprar_tiquetes, crear_reserva
from apps.users.models import User
from apps.wallets.models import Wallet
from apps.wallets.services import depositar

pytestmark = pytest.mark.django_db


def _viajero_payload(doc="1088000111", nombre="Ana", apellido="Pérez"):
    return [
        {
            "documento": doc,
            "tipo_documento": "CC",
            "nombres": nombre,
            "apellidos": apellido,
            "fecha_nacimiento": "1992-06-15",
            "genero": "F",
            "telefono": "3001112233",
            "correo": "ana.viajera@example.invalid",
            "nombre_contacto": "Contacto Emergencia",
            "telefono_contacto": "3009998877",
        }
    ]


def test_hu015_lista_unificada_filtros_plazos_y_estado_checkin(
    catalogo, admin_user, cliente_con_billetera, cliente_client, vuelo_nacional
):
    # 1. Crear una compra activa en vuelo próximo (dentro de ventana de 24 h para check-in)
    origen = Ciudad.objects.get(nombre="Bogotá")
    destino = Ciudad.objects.get(nombre="Medellín")
    soon_dt = timezone.localtime(timezone.now() + timedelta(hours=10))
    vuelo_proximo = programar_vuelo(
        origen_id=origen.pk,
        destino_id=destino.pk,
        fecha_salida=soon_dt.date(),
        hora_salida=soon_dt.time().replace(second=0, microsecond=0),
        costo_persona_economica=Decimal("140000.00"),
        costo_persona_primera=Decimal("210000.00"),
        actor=admin_user,
    )

    compra_activa = comprar_tiquetes(
        cliente=cliente_con_billetera,
        accepted_total=Decimal("140000.00"),
        vuelo_id=vuelo_proximo.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=_viajero_payload("1088000111"),
    )

    # 2. Crear una reserva vigente en otro vuelo futuro
    reserva_vigente = crear_reserva(
        cliente=cliente_con_billetera,
        vuelo_id=vuelo_nacional.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=_viajero_payload("1088000222", "Luis", "Mora"),
    )

    # 3. Crear una compra y cancelarla para el historial de cancelaciones
    origen_c = Ciudad.objects.get(nombre="Cali")
    destino_c = Ciudad.objects.get(nombre="Cartagena")
    vuelo_cancelable = programar_vuelo(
        origen_id=origen_c.pk,
        destino_id=destino_c.pk,
        fecha_salida=date.today() + timedelta(days=6),
        hora_salida=time(14, 0),
        costo_persona_economica=Decimal("180000.00"),
        costo_persona_primera=Decimal("260000.00"),
        actor=admin_user,
    )
    compra_cancelada = comprar_tiquetes(
        cliente=cliente_con_billetera,
        accepted_total=Decimal("180000.00"),
        vuelo_id=vuelo_cancelable.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=_viajero_payload("1088000333", "Sofía", "Castro"),
    )
    cancelar_compra(compra_id=compra_cancelada.pk, cliente=cliente_con_billetera)

    # Consultar historial completo ordenado por fecha descendente
    res_all = cliente_client.get("/api/v1/sales/history/")
    assert res_all.status_code == 200
    items = res_all.json()
    assert len(items) == 3
    fechas = [it["fecha_operacion"] for it in items]
    assert fechas == sorted(fechas, reverse=True)

    # Verificar banderas de compra activa dentro de las 24 h previas
    item_compra = next(
        it for it in items if it["operation_type"] == "COMPRA" and it["id"] == compra_activa.pk
    )
    assert item_compra["localizador"] == compra_activa.localizador
    assert item_compra["can_checkin"] is True
    assert item_compra["can_cancel"] is True
    assert item_compra["tiquetes"][0]["estado_checkin"] == "PENDIENTE"
    assert item_compra["tiquetes"][0]["silla"]["numero_silla"] >= 26

    # Confirmar check-in y verificar que el historial refleje CONFIRMADO y habilite PDF
    ticket_obj = compra_activa.tiquetes.first()
    confirm_checkin(actor=cliente_con_billetera, guest_token=None, ticket_ids=[ticket_obj.pk])

    detail = cliente_client.get(f"/api/v1/sales/history/compra/{compra_activa.pk}/")
    assert detail.status_code == 200
    detail_json = detail.json()
    assert detail_json["tiquetes"][0]["estado_checkin"] == "CONFIRMADO"
    assert detail_json["tiquetes"][0]["can_download_boarding_pass"] is True
    assert detail_json["tiquetes"][0]["can_change_seat"] is False

    # Verificar reserva vigente habilita compra y cancelación
    item_res = next(
        it for it in items if it["operation_type"] == "RESERVA" and it["id"] == reserva_vigente.pk
    )
    assert item_res["can_purchase"] is True
    assert item_res["can_cancel"] is True

    # Filtros por categoría, estado y vuelo
    only_cancel = cliente_client.get("/api/v1/sales/history/?categoria=CANCELACIONES").json()
    assert len(only_cancel) == 1
    assert only_cancel[0]["id"] == compra_cancelada.pk

    by_city = cliente_client.get("/api/v1/sales/history/?vuelo=Medellín").json()
    assert len(by_city) == 1
    assert by_city[0]["id"] == compra_activa.pk

    by_status = cliente_client.get("/api/v1/sales/history/?estado=VIGENTE").json()
    assert len(by_status) == 1
    assert by_status[0]["id"] == reserva_vigente.pk


def test_hu015_auto_libera_reserva_vencida_y_deniega_acceso_ajeno(
    catalogo, cliente_con_billetera, vuelo_nacional
):
    reserva = crear_reserva(
        cliente=cliente_con_billetera,
        vuelo_id=vuelo_nacional.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=_viajero_payload("1088777888"),
    )
    compra = comprar_tiquetes(
        cliente=cliente_con_billetera,
        accepted_total=Decimal("150000.00"),
        vuelo_id=vuelo_nacional.pk,
        clase="ECONOMICA",
        tipo_trayecto="UNICO",
        viajeros_data=_viajero_payload("1088777999", "Pedro", "León"),
    )

    # Forzar vencimiento de la reserva antes de consultar historial
    Reserva.objects.filter(pk=reserva.pk).update(
        limite_vigencia=timezone.now() - timedelta(minutes=2)
    )

    owner_api = APIClient()
    owner_api.force_authenticate(user=cliente_con_billetera)
    res_detail = owner_api.get(f"/api/v1/sales/history/reserva/{reserva.pk}/")
    assert res_detail.status_code == 200
    assert res_detail.json()["estado"] == EstadoReserva.VENCIDA
    assert res_detail.json()["can_purchase"] is False

    # Otro cliente autenticado NO puede ver el detalle de compra ni reserva ajena (Criterio 4)
    intruso = User.objects.create_user(
        email="intruso.hist@example.invalid",
        password="ClaveIntrusoSegura2026!",
        role=User.Role.CLIENTE,
        is_email_verified=True,
        username="intruso_h",
        first_name="Otro",
        last_name="Cliente",
        document_type="CC",
        document_number="444333222",
        birth_date="1991-01-01",
        birth_place="Cali",
        gender="M",
    )
    Wallet.objects.create(user=intruso)
    depositar(intruso.wallet.pk, Decimal("100000.00"), "Seed")

    intruso_api = APIClient()
    intruso_api.force_authenticate(user=intruso)
    assert intruso_api.get(f"/api/v1/sales/history/compra/{compra.pk}/").status_code == 404
    assert intruso_api.get(f"/api/v1/sales/history/reserva/{reserva.pk}/").status_code == 404
    assert intruso_api.get("/api/v1/sales/history/").json() == []
