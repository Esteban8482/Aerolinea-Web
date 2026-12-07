from concurrent.futures import ThreadPoolExecutor
from datetime import date, time, timedelta
from decimal import Decimal
from threading import Barrier
from unittest.mock import patch

import pytest
from django.db import close_old_connections
from django.utils import timezone
from rest_framework.test import APIClient

from apps.flights.models import Silla
from apps.flights.services import programar_vuelo
from apps.sales.cancellations import ResolutionConflict, alternatives, cancel, refund_scope, resolve
from apps.sales.checkin import boarding_pdf
from apps.sales.errors import CancellationResolutionPending, CancellationWindowClosed
from apps.sales.models import CancellationResolution, JourneyNotification, Tiquete
from apps.sales.services import cancelar_compra, comprar_tiquetes
from apps.wallets.models import MovimientoBilletera

pytestmark = pytest.mark.django_db


def traveler(number, child=False):
    return dict(
        documento=str(number),
        tipo_documento="CC",
        nombres="Persona",
        apellidos="Prueba",
        fecha_nacimiento=date.today().replace(year=date.today().year - (10 if child else 30)),
        genero="F",
        correo=f"traveler{number}@example.invalid",
        telefono="3001234567",
        nombre_contacto="Contacto",
        telefono_contacto="3007654321",
    )


@pytest.fixture
def cancelled_group(cliente_con_billetera, vuelo_nacional, admin_user):
    purchase = comprar_tiquetes(
        cliente_con_billetera,
        vuelo_nacional.pk,
        viajeros_data=[traveler(1), traveler(2, True)],
        accepted_total=Decimal("300000"),
    )
    cancel(admin_user, vuelo_nacional.pk, "Cancelación aprobada")
    return CancellationResolution.objects.get(purchase=purchase)


@pytest.fixture
def replacement(vuelo_nacional, admin_user):
    return programar_vuelo(
        origen_id=vuelo_nacional.ruta.origen_id,
        destino_id=vuelo_nacional.ruta.destino_id,
        fecha_salida=date.today() + timedelta(days=6),
        hora_salida=time(10),
        costo_persona_economica="900000",
        costo_persona_primera="1000000",
        actor=admin_user,
    )


def round_trip(cliente, outbound, admin):
    inbound = programar_vuelo(
        origen_id=outbound.ruta.destino_id,
        destino_id=outbound.ruta.origen_id,
        fecha_salida=date.today() + timedelta(days=8),
        hora_salida=time(10),
        costo_persona_economica="150000",
        costo_persona_primera="220000",
        actor=admin,
    )
    purchase = comprar_tiquetes(
        cliente,
        outbound.pk,
        viajeros_data=[traveler(31), traveler(32, True)],
        tipo_trayecto="COMPLETO",
        vuelo_regreso_id=inbound.pk,
        accepted_total=Decimal("600000"),
    )
    return purchase, inbound


def test_cancel_creates_pending_group_without_refunds_and_notifies_only_buyer(cancelled_group):
    r = cancelled_group
    assert r.tickets.filter(estado="PENDIENTE_RESOLUCION").count() == 2
    assert not MovimientoBilletera.objects.filter(tipo="REEMBOLSO").exists()
    jobs = JourneyNotification.objects.filter(subject="Gestiona la cancelación de tu vuelo")
    assert list(jobs.values_list("recipient", flat=True)) == [r.purchase.cliente.email]
    assert f"/cancelaciones/{r.pk}" in jobs.get().body
    assert r.purchase.tiquetes.filter(estado="ACTIVO").count() == 0


def test_group_relocation_preserves_prices_seat_limit_and_retry(cancelled_group, replacement):
    r = cancelled_group
    original = r.tickets.order_by("pk").first()
    original.numero_cambios_silla = 1
    original.save()
    before = r.purchase.cliente.wallet.balance
    assert [f.pk for f in alternatives(r)] == [replacement.pk]
    result = resolve(r.purchase.cliente, r.pk, "RELOCATE", replacement.pk)
    assert result.status == "RELOCATED"
    new = Tiquete.objects.filter(replacement_of__cancellation_resolution=r)
    assert new.count() == 2
    assert set(new.values_list("precio_pagado", flat=True)) == {Decimal("150000")}
    assert new.get(replacement_of=original).numero_cambios_silla == 1
    assert set(new.values_list("estado_checkin", flat=True)) == {"PENDIENTE"}
    r.purchase.refresh_from_db()
    assert not r.purchase.disrupted
    resolve(r.purchase.cliente, r.pk, "RELOCATE", replacement.pk)
    assert new.count() == 2
    assert r.purchase.cliente.wallet.balance == before
    with pytest.raises(ResolutionConflict):
        resolve(r.purchase.cliente, r.pk, "REFUND")

    replacement.salida_utc = timezone.now() + timedelta(minutes=30)
    replacement.save(update_fields=["salida_utc"])
    r.purchase.disrupted = True
    r.purchase.save(update_fields=["disrupted"])
    with pytest.raises(CancellationWindowClosed):
        cancelar_compra(r.purchase_id, r.purchase.cliente)
    assert not MovimientoBilletera.objects.filter(tipo="REEMBOLSO").exists()


def test_full_group_capacity_conflict_keeps_refund_available(cancelled_group, replacement):
    replacement.cupos_disponibles_economica = 1
    replacement.save()
    assert alternatives(cancelled_group) == []
    with pytest.raises(ResolutionConflict):
        resolve(cancelled_group.purchase.cliente, cancelled_group.pk, "RELOCATE", replacement.pk)
    cancelled_group.refresh_from_db()
    assert cancelled_group.status == "PENDING"
    result = resolve(cancelled_group.purchase.cliente, cancelled_group.pk, "REFUND")
    assert result.status == "REFUNDED"
    resolve(cancelled_group.purchase.cliente, cancelled_group.pk, "REFUND")
    assert MovimientoBilletera.objects.filter(tipo="REEMBOLSO").count() == 2
    assert sum(
        MovimientoBilletera.objects.filter(tipo="REEMBOLSO").values_list("valor", flat=True)
    ) == Decimal("300000")
    cancelled_group.purchase.refresh_from_db()
    assert not cancelled_group.purchase.disrupted


def test_refunding_outbound_cascades_to_return_and_is_repeat_safe(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    balance_before_purchase = cliente_con_billetera.wallet.balance
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cancel(admin_user, vuelo_nacional.pk, "Cancelación del tramo de ida")
    resolution = CancellationResolution.objects.get(purchase=purchase, flight=vuelo_nacional)

    purchase.refresh_from_db()
    assert purchase.disrupted
    _, preview = refund_scope(resolution)
    assert preview["includes_related_return"]
    assert Decimal(preview["total"]) == purchase.valor_pagado
    result = resolve(cliente_con_billetera, resolution.pk, "REFUND")
    assert result.credited_tickets.count() == 4
    assert result.status == "REFUNDED"
    assert purchase.tiquetes.filter(estado="CANCELADO", refund__isnull=False).count() == 4
    assert not purchase.tiquetes.filter(estado__in=["ACTIVO", "PENDIENTE_RESOLUCION"]).exists()
    assert inbound.cupos_disponibles_economica == inbound.cupos_economica
    assert (
        MovimientoBilletera.objects.filter(
            wallet=cliente_con_billetera.wallet, tipo="REEMBOLSO"
        ).count()
        == 4
    )

    resolve(cliente_con_billetera, resolution.pk, "REFUND")
    cliente_con_billetera.wallet.refresh_from_db()
    purchase.refresh_from_db()
    assert cliente_con_billetera.wallet.balance == balance_before_purchase
    assert purchase.estado == "CANCELADA" and not purchase.disrupted
    assert (
        MovimientoBilletera.objects.filter(
            wallet=cliente_con_billetera.wallet, tipo="REEMBOLSO"
        ).count()
        == 4
    )


def test_refunding_relocated_outbound_cascades_to_return(
    cliente_con_billetera, vuelo_nacional, admin_user, replacement
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cancel(admin_user, vuelo_nacional.pk, "Cancelación inicial de ida")
    first_resolution = CancellationResolution.objects.get(purchase=purchase, flight=vuelo_nacional)
    resolve(cliente_con_billetera, first_resolution.pk, "RELOCATE", replacement.pk)

    cancel(admin_user, replacement.pk, "Nueva cancelación de la ida reubicada")
    second_resolution = CancellationResolution.objects.get(purchase=purchase, flight=replacement)
    resolve(cliente_con_billetera, second_resolution.pk, "REFUND")

    purchase.refresh_from_db()
    assert purchase.estado == "CANCELADA" and not purchase.disrupted
    assert (
        purchase.tiquetes.filter(vuelo=inbound, estado="CANCELADO", refund__isnull=False).count()
        == 2
    )
    assert purchase.tiquetes.filter(refund__isnull=False).count() == 4
    assert not purchase.tiquetes.filter(estado__in=["ACTIVO", "PENDIENTE_RESOLUCION"]).exists()


def test_refunding_outbound_resolves_a_pending_return_cancellation(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cancel(admin_user, vuelo_nacional.pk, "Cancelación de ida")
    outbound_resolution = CancellationResolution.objects.get(
        purchase=purchase, flight=vuelo_nacional
    )
    cancel(admin_user, inbound.pk, "Cancelación de regreso")
    return_resolution = CancellationResolution.objects.get(purchase=purchase, flight=inbound)

    resolve(cliente_con_billetera, outbound_resolution.pk, "REFUND")
    outbound_resolution.refresh_from_db()
    return_resolution.refresh_from_db()
    purchase.refresh_from_db()
    assert outbound_resolution.status == return_resolution.status == "REFUNDED"
    assert not purchase.disrupted
    assert purchase.tiquetes.filter(estado="CANCELADO", refund__isnull=False).count() == 4


def test_pending_airline_resolution_blocks_whole_ordinary_cancellation(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cliente_con_billetera.wallet.refresh_from_db()
    balance_before = cliente_con_billetera.wallet.balance
    cancel(admin_user, vuelo_nacional.pk, "Cancelación de ida")

    with pytest.raises(CancellationResolutionPending):
        cancelar_compra(purchase.pk, cliente_con_billetera)

    cliente_con_billetera.wallet.refresh_from_db()
    assert cliente_con_billetera.wallet.balance == balance_before
    assert (
        purchase.tiquetes.filter(vuelo=inbound, estado="ACTIVO", refund__isnull=True).count() == 2
    )
    assert not MovimientoBilletera.objects.filter(tipo="REEMBOLSO").exists()


def test_round_trip_cancellation_checks_every_deadline_before_refunding(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    inbound.salida_utc = timezone.now() + timedelta(minutes=30)
    inbound.save(update_fields=["salida_utc"])

    with pytest.raises(CancellationWindowClosed):
        cancelar_compra(purchase.pk, cliente_con_billetera)

    assert purchase.tiquetes.filter(estado="ACTIVO", refund__isnull=True).count() == 4
    assert not MovimientoBilletera.objects.filter(tipo="REEMBOLSO").exists()


def test_relocation_options_never_place_outbound_after_return(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    on_time = programar_vuelo(
        origen_id=vuelo_nacional.ruta.origen_id,
        destino_id=vuelo_nacional.ruta.destino_id,
        fecha_salida=date.today() + timedelta(days=6),
        hora_salida=time(10),
        costo_persona_economica="900000",
        costo_persona_primera="1000000",
        actor=admin_user,
    )
    after_return = programar_vuelo(
        origen_id=vuelo_nacional.ruta.origen_id,
        destino_id=vuelo_nacional.ruta.destino_id,
        fecha_salida=date.today() + timedelta(days=10),
        hora_salida=time(10),
        costo_persona_economica="900000",
        costo_persona_primera="1000000",
        actor=admin_user,
    )
    cancel(admin_user, vuelo_nacional.pk, "Cancelación de ida")
    resolution = CancellationResolution.objects.get(purchase=purchase, flight=vuelo_nacional)

    assert inbound.salida_utc < after_return.salida_utc
    assert [flight.pk for flight in alternatives(resolution)] == [on_time.pk]


def test_relocation_options_keep_return_after_outbound(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    earlier_return = programar_vuelo(
        origen_id=vuelo_nacional.ruta.destino_id,
        destino_id=vuelo_nacional.ruta.origen_id,
        fecha_salida=date.today() + timedelta(days=4),
        hora_salida=time(10),
        costo_persona_economica="150000",
        costo_persona_primera="220000",
        actor=admin_user,
    )
    later_return = programar_vuelo(
        origen_id=vuelo_nacional.ruta.destino_id,
        destino_id=vuelo_nacional.ruta.origen_id,
        fecha_salida=date.today() + timedelta(days=10),
        hora_salida=time(10),
        costo_persona_economica="150000",
        costo_persona_primera="220000",
        actor=admin_user,
    )
    cancel(admin_user, inbound.pk, "Cancelación de regreso")
    resolution = CancellationResolution.objects.get(purchase=purchase, flight=inbound)

    assert earlier_return.salida_utc < vuelo_nacional.llegada_utc
    assert [flight.pk for flight in alternatives(resolution)] == [later_return.pk]


def test_relocation_group_rollback(cancelled_group, replacement):
    original_create = Tiquete.objects.create
    count = 0

    def fail_second(**kwargs):
        nonlocal count
        count += 1
        if count == 2:
            raise RuntimeError("injected")
        return original_create(**kwargs)

    with (
        patch.object(Tiquete.objects, "create", side_effect=fail_second),
        pytest.raises(RuntimeError),
    ):
        resolve(cancelled_group.purchase.cliente, cancelled_group.pk, "RELOCATE", replacement.pk)
    assert (
        Tiquete.objects.filter(replacement_of__cancellation_resolution=cancelled_group).count() == 0
    )
    assert not Silla.objects.filter(vuelo=replacement, estado="OCUPADA").exists()
    cancelled_group.refresh_from_db()
    assert cancelled_group.status == "PENDING"


def test_resolution_ownership_and_confirmation(cancelled_group, admin_user):
    client = APIClient()
    client.force_authenticate(cancelled_group.purchase.cliente)
    endpoint = f"/api/v1/sales/cancellations/{cancelled_group.pk}/"
    assert client.get(endpoint).status_code == 200
    assert client.post(endpoint, {"decision": "REFUND", "confirmed": False}).status_code == 400
    preview = client.get(endpoint).data["refund_preview"]
    assert (
        client.post(
            endpoint, {"decision": "REFUND", "confirmed": True, "preview_version": "old"}
        ).status_code
        == 409
    )
    response = client.post(
        endpoint, {"decision": "REFUND", "confirmed": True, "preview_version": preview["version"]}
    )
    assert response.status_code == 200
    assert Decimal(response.data["refunded_amount"]) == Decimal(preview["total"])
    client.force_authenticate(admin_user)
    assert client.post(endpoint, {"decision": "REFUND", "confirmed": True}).status_code == 403
    panel = client.get(f"/api/v1/sales/flights/{cancelled_group.flight_id}/cancellation-panel/")
    assert panel.data["summary"]["REFUNDED"] == 2


def test_cancel_invalidates_boarding_and_is_repeat_safe(cancelled_group, admin_user):
    from rest_framework.exceptions import ValidationError

    cancel(admin_user, cancelled_group.flight_id, "Reintento")
    assert CancellationResolution.objects.count() == 1
    with pytest.raises(ValidationError):
        boarding_pdf(cancelled_group.tickets.first())


@pytest.mark.django_db(transaction=True)
def test_concurrent_incompatible_resolutions_have_one_outcome(cancelled_group, replacement):
    barrier = Barrier(2)
    buyer, pk, destination = cancelled_group.purchase.cliente, cancelled_group.pk, replacement.pk

    def attempt(decision):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            return resolve(
                buyer, pk, decision, destination if decision == "RELOCATE" else None
            ).status
        except ResolutionConflict:
            return "conflict"
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, ["RELOCATE", "REFUND"]))
    assert results.count("conflict") == 1
    cancelled_group.refresh_from_db()
    assert cancelled_group.status in ("RELOCATED", "REFUNDED")
    assert not (
        Tiquete.objects.filter(replacement_of__cancellation_resolution=cancelled_group).exists()
        and MovimientoBilletera.objects.filter(tipo="REEMBOLSO").exists()
    )


def test_preview_changes_when_return_has_been_performed(
    cliente_con_billetera, vuelo_nacional, admin_user
):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cancel(admin_user, vuelo_nacional.pk, "Cancelación de ida")
    resolution = CancellationResolution.objects.get(purchase=purchase)
    before = refund_scope(resolution)[1]
    inbound.estado = "REALIZADO"
    inbound.save(update_fields=["estado"])
    with pytest.raises(ResolutionConflict):
        resolve(cliente_con_billetera, resolution.pk, "REFUND", preview_version=before["version"])
    after = refund_scope(resolution)[1]
    assert not after["includes_related_return"]
    resolve(cliente_con_billetera, resolution.pk, "REFUND", preview_version=after["version"])
    assert not purchase.tiquetes.filter(vuelo=inbound, refund__isnull=False).exists()


def test_return_only_preview(cliente_con_billetera, vuelo_nacional, admin_user):
    purchase, inbound = round_trip(cliente_con_billetera, vuelo_nacional, admin_user)
    cancel(admin_user, inbound.pk, "Cancelación de regreso")
    resolution = CancellationResolution.objects.get(purchase=purchase)
    preview = refund_scope(resolution)[1]
    assert [segment["flight_id"] for segment in preview["segments"]] == [inbound.pk]
    assert not preview["includes_related_return"]


@pytest.mark.parametrize("action", ["REFUND", "RELOCATE"])
def test_rescheduled_group_keeps_reallocated_seat_safe(
    cliente_con_billetera, vuelo_nacional, admin_user, replacement, action
):
    from apps.flights.services import editar_vuelo
    from apps.sales.services import cambiar_silla_tiquete

    buyer = cliente_con_billetera
    purchase, inbound = round_trip(buyer, vuelo_nacional, admin_user)
    editar_vuelo(
        vuelo_nacional.pk,
        fecha_salida=inbound.fecha_salida + timedelta(days=1),
        actor=admin_user,
        motivo="Conflicto de horarios",
    )
    resolution = purchase.cancellations.get(status="PENDING")
    assert resolution.tickets.count() == 2
    seat = resolution.tickets.first().silla
    other = comprar_tiquetes(
        buyer, vuelo_nacional.pk, viajeros_data=[traveler(90)], accepted_total="150000"
    ).tiquetes.get()
    if other.silla_id != seat.pk:
        cambiar_silla_tiquete(other.pk, seat.pk, buyer)
    resolve(buyer, resolution.pk, action, replacement.pk if action == "RELOCATE" else None)
    seat.refresh_from_db()
    vuelo_nacional.refresh_from_db()
    assert seat.estado == "OCUPADA"
    assert vuelo_nacional.cupos_disponibles_economica == vuelo_nacional.cupos_economica - 1
    assert not purchase.cancellations.filter(status="PENDING").exists()
