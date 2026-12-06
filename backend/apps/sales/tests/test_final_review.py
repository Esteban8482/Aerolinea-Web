"""Acceptance review: normalized storage bounds and domain mutation boundaries."""

from datetime import date, time

import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.test import APIClient

from apps.flights.services import calcular_llegada
from apps.sales.checkin import authorized_tickets, request_link
from apps.sales.models import Compra, JourneyNotification, Reserva, Tiquete, Viajero
from apps.sales.tests.test_final_integrity import authenticated, traveler
from apps.users.administration_services import manage_administrator
from apps.users.models import AdministrationEvent, User
from apps.wallets.models import Wallet


@pytest.mark.django_db
@pytest.mark.parametrize("operation", ["reservations", "purchases"])
def test_normalized_document_storage_bounds_return_400_without_writes(
    operation, vuelo_nacional, cliente_con_billetera
):
    client = APIClient()
    client.force_authenticate(cliente_con_billetera)
    payload = {
        "vuelo_id": vuelo_nacional.pk,
        "clase": "ECONOMICA",
        "viajeros": [traveler("ß" * 30)],
    }
    if operation == "purchases":
        payload["accepted_total"] = "150000.00"
    wallet = Wallet.objects.get(user=cliente_con_billetera)
    before = (wallet.balance, wallet.movimientos.count(), Viajero.objects.count())
    response = client.post(
        f"/api/v1/sales/{operation}/", payload, format="json", HTTP_IDEMPOTENCY_KEY="unicode-bound"
    )
    assert response.status_code == 400, response.content
    wallet.refresh_from_db()
    vuelo_nacional.refresh_from_db()
    assert before == (wallet.balance, wallet.movimientos.count(), Viajero.objects.count())
    assert (
        not Compra.objects.exists()
        and not Reserva.objects.exists()
        and not Tiquete.objects.exists()
    )
    assert vuelo_nacional.cupos_disponibles_economica == 125


@pytest.mark.django_db
def test_model_validation_rechecks_document_after_normalization(cliente_con_billetera):
    user = cliente_con_billetera
    user.document_number = "ß" * 20
    with pytest.raises(DjangoValidationError):
        user.full_clean(validate_unique=False, validate_constraints=False)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data", [{"is_staff": True}, {"is_superuser": True}, {"email": "changed@example.invalid"}]
)
def test_admin_domain_update_does_not_accept_privileged_or_identity_fields(data, admin_user):
    root = User.objects.create_root(root_id="review-root", password="SyntheticReviewPassword2026!")
    with pytest.raises(ValidationError):
        manage_administrator(
            actor=root,
            admin_id=admin_user.pk,
            action=AdministrationEvent.Action.UPDATE,
            origin="127.0.0.1",
            data=data,
        )
    admin_user.refresh_from_db()
    assert not admin_user.is_staff and not admin_user.is_superuser
    assert admin_user.email == "admin.sales@example.invalid"
    assert AdministrationEvent.objects.filter(kind=AdministrationEvent.Kind.DENIED).exists()


def test_unrepresentable_arrival_has_controlled_validation_error():
    with pytest.raises(ValidationError):
        calcular_llegada(date(9999, 12, 31), time(23), 2880, "America/Bogota", "Europe/Madrid")


@pytest.mark.django_db
def test_root_denied_with_actual_valid_guest_access(
    vuelo_nacional, cliente_con_billetera, settings
):
    from apps.sales.services import comprar_tiquetes

    settings.GUEST_CHECKIN_FRONTEND_URL = "https://example.invalid/check-in"
    purchase = comprar_tiquetes(
        cliente_con_billetera,
        vuelo_nacional.pk,
        "ECONOMICA",
        [traveler("REVIEW-GUEST")],
        accepted_total="150000",
    )
    request_link(purchase.localizador, "CC", "REVIEW-GUEST", "traveler.final@example.invalid")
    token = (
        JourneyNotification.objects.get(guest_access__isnull=False)
        .body.split("#token=")[1]
        .split(".")[0]
    )
    assert authorized_tickets(token=token).count() == 1
    root = User.objects.create_root(root_id="review-root", password="SyntheticReviewPassword2026!")
    client = authenticated(root)
    assert client.get("/api/v1/sales/check-in/", HTTP_X_CHECKIN_TOKEN=token).status_code == 403
    with pytest.raises(PermissionDenied):
        authorized_tickets(actor=root, token=token)


@pytest.mark.django_db
def test_unknown_admin_domain_operation_does_not_corrupt_audit(admin_user):
    root = User.objects.create_root(root_id="review-root", password="SyntheticReviewPassword2026!")
    with pytest.raises(ValidationError):
        manage_administrator(
            actor=root,
            admin_id=admin_user.pk,
            action="unsupported-" * 10,
            origin="127.0.0.1",
            data={"first_name": "Changed"},
        )
    admin_user.refresh_from_db()
    assert admin_user.first_name == "Admin"
    event = AdministrationEvent.objects.get(kind=AdministrationEvent.Kind.DENIED)
    assert event.action == AdministrationEvent.Action.UPDATE
