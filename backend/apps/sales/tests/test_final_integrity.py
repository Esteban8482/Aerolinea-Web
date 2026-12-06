"""Cross-domain hardening regressions on real PostgreSQL inventory and finance."""

import io
import json
from datetime import date, time, timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError as DjangoError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models import F
from django.urls import URLResolver, get_resolver
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.test import APIClient

from apps.chatbot.domain import has_availability
from apps.flights.models import Ciudad, Ruta, Vuelo
from apps.flights.operations import create_promotion
from apps.flights.serializers import VueloListSerializer
from apps.flights.services import actualizar_ruta, crear_ruta, editar_vuelo, programar_vuelo
from apps.sales.models import Compra, Reserva, Tiquete
from apps.sales.rules import money
from apps.sales.serializers import ComprarTiquetesSerializer, CrearReservaSerializer
from apps.sales.services import (
    cancelar_compra,
    comprar_tiquetes,
    crear_reserva,
    liberar_reserva_si_vencida,
)
from apps.users.administration_services import create_administrator, manage_administrator
from apps.users.models import AccountSession, AdministrationEvent, User
from apps.users.root_access import ROOT_ACCESS
from apps.users.validators import birth_date, personal_name, phone_number
from apps.wallets.models import Wallet
from apps.wallets.services import depositar

PASSWORD = "SyntheticIntegrityPassword2026!"


def traveler(document="FINAL-001", birth="1990-01-01"):
    return dict(
        documento=document,
        tipo_documento="CC",
        nombres="María José",
        apellidos="D'Ávila-García",
        fecha_nacimiento=birth,
        genero="F",
        telefono="+57 (300) 123-4567",
        correo="traveler.final@example.invalid",
        nombre_contacto="Ana María",
        telefono_contacto="+1 202 555 0123",
    )


def root_user():
    return User.objects.create_root(root_id="integrity-root", password=PASSWORD)


def authenticated(user):
    client = APIClient()
    client.force_login(user)
    AccountSession.objects.create(user=user, session_id=client.session.session_key)
    return client


def audit():
    stream = io.StringIO()
    call_command("audit_integrity", "--json", stdout=stream)
    return json.loads(stream.getvalue())


@pytest.mark.django_db
def test_root_entire_registered_route_matrix():
    root = root_user()
    client = authenticated(root)

    def registered(patterns, prefix=""):
        import re

        for entry in patterns:
            path = prefix + str(entry.pattern)
            if isinstance(entry, URLResolver):
                yield from registered(entry.url_patterns, path)
            elif path.startswith("api/") and getattr(entry.callback, "cls", None):
                cls = entry.callback.cls
                endpoint = "/" + re.sub(r"<int:\w+>", "1", path)
                endpoint = re.sub(r"<str:\w+>", "deactivate", endpoint)
                yield endpoint, cls

    checked = 0
    for endpoint, cls in registered(get_resolver().url_patterns):
        if endpoint == "/api/health/":
            continue
        identity = cls.__module__ + "." + cls.__name__
        for method in ["get", "post", "patch", "delete"]:
            if not hasattr(cls, method) or method.upper() in ROOT_ACCESS.get(identity, set()):
                continue
            response = getattr(client, method)(
                endpoint, {}, format="json", HTTP_X_CHECKIN_TOKEN="synthetic-guest-token"
            )
            assert response.status_code == 403, (endpoint, method, response.content)
            checked += 1
    assert checked >= 50
    assert client.get("/api/v1/auth/session/").json()["role"] == "ROOT"
    assert client.get("/api/health/").status_code == 200
    assert APIClient().get("/api/v1/flights/cities/").status_code == 200


@pytest.mark.django_db(transaction=True)
def test_admin_lifecycle_preserves_flight_and_revokes_access(catalogo, settings):
    root = root_user()
    admin = create_administrator(
        actor=root,
        data={
            "email": "lifecycle@example.invalid",
            "password": PASSWORD,
            "phone": "+57 300 1234567",
        },
        origin="127.0.0.1",
    )
    assert admin.phone == "+57 300 1234567"
    assert not Wallet.objects.filter(user=admin).exists()
    from apps.users.auth_services import recovery_token, request_recovery
    from apps.users.models import EmailVerification, PasswordRecovery

    settings.PASSWORD_RECOVERY_FRONTEND_URL = "https://example.invalid/restablecer"
    request_recovery(email=admin.email, origin="127.0.0.1")
    recovery = PasswordRecovery.objects.get(user=admin)
    old_token = recovery_token(recovery)
    verification = EmailVerification.objects.create(
        user=admin, recipient=admin.email, expires_at=timezone.now() + timedelta(hours=1)
    )
    session = authenticated(admin)
    old_key = session.session.session_key
    a = Ciudad.objects.get(nombre="Bogotá")
    b = Ciudad.objects.get(nombre="Pereira")
    flight = programar_vuelo(
        a.pk,
        b.pk,
        timezone.localdate() + timedelta(days=4),
        time(12),
        Decimal("90000"),
        Decimal("150000"),
        actor=admin,
    )
    manage_administrator(
        actor=root,
        admin_id=admin.pk,
        action=AdministrationEvent.Action.DEACTIVATE,
        origin="127.0.0.1",
    )
    assert not AccountSession.objects.filter(session_id=old_key).exists()
    recovery.refresh_from_db()
    verification.refresh_from_db()
    assert recovery.superseded_at and verification.superseded_at
    anon = APIClient()
    assert anon.post(
        "/api/v1/auth/login/", {"email": admin.email, "password": PASSWORD}, format="json"
    ).status_code in {401, 403}
    assert (
        anon.post(
            "/api/v1/auth/password-recovery/", {"email": admin.email}, format="json"
        ).status_code
        == 202
    )
    assert PasswordRecovery.objects.filter(user=admin).count() == 1
    assert session.get("/api/v1/auth/session/").json()["authenticated"] is False
    assert session.post("/api/v1/flights/", {}, format="json").status_code == 403
    assert Vuelo.objects.get(pk=flight.pk).creado_por_id == admin.pk
    api = authenticated(root)
    response = api.patch(
        f"/api/v1/users/administrators/{admin.pk}/",
        {"email": "immutable@example.invalid"},
        format="json",
    )
    assert response.status_code == 400
    assert (
        api.post(
            f"/api/v1/users/administrators/{admin.pk}/reactivate/",
            {"confirmed": False},
            format="json",
        ).status_code
        == 400
    )
    assert (
        api.post(
            f"/api/v1/users/administrators/{admin.pk}/reactivate/",
            {"confirmed": True},
            format="json",
        ).status_code
        == 200
    )
    admin.refresh_from_db()
    assert admin.is_active
    assert (
        anon.post(
            "/api/v1/auth/password-reset/",
            {
                "token": old_token,
                "password": "FreshSyntheticPassword2026!",
                "password_confirmation": "FreshSyntheticPassword2026!",
            },
            format="json",
        ).status_code
        == 400
    )
    assert not AccountSession.objects.filter(session_id=old_key).exists()
    assert session.get("/api/v1/auth/session/").json()["authenticated"] is False
    csrf = api.get("/api/v1/auth/csrf/").json()["csrf_token"]
    fresh = APIClient()
    fresh.credentials(HTTP_X_CSRFTOKEN=csrf)
    assert (
        fresh.post(
            "/api/v1/auth/login/", {"email": admin.email, "password": PASSWORD}, format="json"
        ).status_code
        == 200
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "field,value",
    [
        ("nombres", "12345"),
        ("nombres", "\x00Ana"),
        ("telefono", "12"),
        ("telefono_contacto", "1234567890123456"),
        ("fecha_nacimiento", "1800-01-01"),
        ("fecha_nacimiento", "2999-01-01"),
    ],
)
def test_shared_traveler_rejections(field, value, vuelo_nacional, cliente_con_billetera):
    data = traveler()
    data[field] = value
    before = (
        Compra.objects.count(),
        Reserva.objects.count(),
        Tiquete.objects.count(),
        Wallet.objects.get(user=cliente_con_billetera).balance,
    )
    for serializer in [CrearReservaSerializer, ComprarTiquetesSerializer]:
        payload = dict(vuelo_id=vuelo_nacional.pk, clase="ECONOMICA", viajeros=[data])
        if serializer == ComprarTiquetesSerializer:
            payload["accepted_total"] = "150000"
        assert not serializer(data=payload).is_valid()
    with pytest.raises((APIException, DjangoError)):
        crear_reserva(cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [data])
    assert before == (
        Compra.objects.count(),
        Reserva.objects.count(),
        Tiquete.objects.count(),
        Wallet.objects.get(user=cliente_con_billetera).balance,
    )


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-1", "0", "0.001", "1.000", "1000000000000"])
def test_invalid_money(value):
    with pytest.raises(ValidationError):
        money(value)


def test_calendar_and_unicode_semantics():
    assert birth_date("2008-02-29", minimum=18, on=date(2026, 3, 1)) == date(2008, 2, 29)
    from django.core.exceptions import ValidationError as DjangoError

    with pytest.raises(DjangoError):
        birth_date("2008-02-29", minimum=18, on=date(2026, 2, 28))
    assert personal_name("María-José D'Ávila")
    assert phone_number("+44 (20) 7946-0958")


@pytest.mark.django_db
def test_numeric_prices_and_precision(vuelo_nacional, admin_user):
    flight = vuelo_nacional
    flight.costo_persona_economica = Decimal("90000")
    flight.costo_persona_primera = Decimal("150000")
    flight.save()
    assert VueloListSerializer(flight).data["clase_aplicable"] == "ECONOMICA"
    promotion = create_promotion(
        admin_user,
        flight.pk,
        "PRIMERA_CLASE",
        Decimal("80000"),
        timezone.now() - timedelta(seconds=1),
        timezone.now() + timedelta(days=1),
    )
    assert VueloListSerializer(flight).data["clase_aplicable"] == "PRIMERA_CLASE"
    flight.cupos_disponibles_primera = 0
    assert VueloListSerializer(flight).data["clase_aplicable"] == "ECONOMICA"
    flight.cupos_disponibles_primera = 25
    promotion.active = False
    promotion.save()
    flight.costo_persona_primera = Decimal("90000")
    assert Decimal(VueloListSerializer(flight).data["precio_por_persona"]) == Decimal("90000.00")
    with pytest.raises((APIException, DjangoError)):
        editar_vuelo(
            flight.pk,
            costo_persona_economica="10000000000.00",
            actor=admin_user,
            motivo="Precision",
        )


@pytest.mark.django_db
def test_route_duplicate_and_live_claims(vuelo_nacional, admin_user, cliente_con_billetera):
    route = vuelo_nacional.ruta
    duration = vuelo_nacional.tiempo_vuelo_min
    from apps.flights.errors import DuplicateRoute

    with pytest.raises(DuplicateRoute):
        crear_ruta(
            origen_id=route.origen_id,
            destino_id=route.destino_id,
            tipo_vuelo=route.tipo_vuelo,
            duracion_min=99,
            actor=admin_user,
        )
    actualizar_ruta(actor=admin_user, ruta_id=route.pk, data={"duracion_min": 99})
    vuelo_nacional.refresh_from_db()
    assert vuelo_nacional.tiempo_vuelo_min == duration
    reservation = crear_reserva(cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()])
    with pytest.raises(ValidationError):
        actualizar_ruta(actor=admin_user, ruta_id=route.pk, data={"activa": False})
    reservation.limite_vigencia = timezone.now()
    reservation.save()
    assert liberar_reserva_si_vencida(reservation)
    assert not liberar_reserva_si_vencida(reservation)
    actualizar_ruta(actor=admin_user, ruta_id=route.pk, data={"activa": False})
    assert not Ruta.objects.get(pk=route.pk).activa


@pytest.mark.django_db
@pytest.mark.parametrize(
    "extra",
    [{"clase": "PRIMERA_CLASE"}, {"vuelo_id": 999}, {"viajeros": [traveler()]}, {"is_staff": True}],
)
def test_conversion_rejects_conflicts(extra, vuelo_nacional, cliente_con_billetera):
    reservation = crear_reserva(cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()])
    client = APIClient()
    client.force_authenticate(cliente_con_billetera)
    before = Wallet.objects.get(user=cliente_con_billetera).balance
    response = client.post(
        "/api/v1/sales/purchases/",
        {"reserva_id": reservation.pk, "accepted_total": "150000", **extra},
        format="json",
        HTTP_IDEMPOTENCY_KEY="contradiction",
    )
    assert response.status_code == 400, response.content
    assert not Compra.objects.exists()
    assert Wallet.objects.get(user=cliente_con_billetera).balance == before
    assert Reserva.objects.get(pk=reservation.pk).estado == "VIGENTE"


@pytest.mark.django_db
def test_refund_storage_headroom_is_atomic(vuelo_nacional, cliente_con_billetera):
    purchase = comprar_tiquetes(
        cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()], accepted_total="150000"
    )
    wallet = Wallet.objects.get(user=cliente_con_billetera)
    depositar(wallet.pk, Decimal("999999999999.99") - wallet.balance)
    before = wallet.movimientos.count()
    with pytest.raises(APIException):
        cancelar_compra(purchase.pk, cliente_con_billetera)
    wallet.refresh_from_db()
    assert wallet.balance == Decimal("999999999999.99")
    assert wallet.movimientos.count() == before
    assert Tiquete.objects.get(compra=purchase).estado == "ACTIVO"
    assert not Tiquete.objects.filter(compra=purchase, refund__isnull=False).exists()


@pytest.mark.django_db
def test_chatbot_individual_legs_without_compatible_pair(catalogo, admin_user):
    a = Ciudad.objects.get(nombre="Pereira")
    b = Ciudad.objects.get(nombre="Bogotá")
    day = timezone.localdate() + timedelta(days=4)
    programar_vuelo(a.pk, b.pk, day, time(20), 90000, 150000, actor=admin_user)
    programar_vuelo(b.pk, a.pk, day, time(10), 90000, 150000, actor=admin_user)
    criteria = dict(
        origen_id=a.pk,
        destino_id=b.pk,
        fecha_salida=day.isoformat(),
        fecha_regreso=day.isoformat(),
        tipo_trayecto="COMPLETO",
        pasajeros=1,
        clase="ECONOMICA",
    )
    assert not has_availability(criteria)
    programar_vuelo(b.pk, a.pk, day + timedelta(days=1), time(10), 90000, 150000, actor=admin_user)
    criteria["fecha_regreso"] = (day + timedelta(days=1)).isoformat()
    assert has_availability(criteria)


@pytest.mark.django_db(transaction=True)
def test_audit_real_sequences_and_corruption(vuelo_nacional, cliente_con_billetera):
    root_user()
    purchase = comprar_tiquetes(
        cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()], accepted_total="150000"
    )
    assert audit()["violations"] == 0
    cancelar_compra(purchase.pk, cliente_con_billetera)
    assert audit()["violations"] == 0
    wallet = Wallet.objects.get(user=cliente_con_billetera)
    Wallet.objects.filter(pk=wallet.pk).update(balance=F("balance") + 1)
    output = io.StringIO()
    with pytest.raises(CommandError):
        call_command("audit_integrity", "--json", stdout=output)
    report = json.loads(output.getvalue())
    assert any(f["code"] == "wallet_balance" for f in report["findings"])
    wallet.refresh_from_db()
    assert wallet.balance == Decimal("2000001.00")
    assert "traveler.final" not in output.getvalue()


def concurrent(*jobs):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from django.db import close_old_connections, connections

    barrier = Barrier(len(jobs))

    def run(job):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            job()
            return "ok"
        except APIException as exc:
            return exc.default_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        return list(pool.map(run, jobs))


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["create", "reserve", "purchase"])
def test_route_closure_races_commercial_operations(
    operation, vuelo_nacional, admin_user, cliente_con_billetera
):
    route = vuelo_nacional.ruta

    def close_route():
        actualizar_ruta(actor=admin_user, ruta_id=route.pk, data={"activa": False})

    def commercial():
        if operation == "create":
            programar_vuelo(
                route.origen_id,
                route.destino_id,
                timezone.localdate() + timedelta(days=8),
                time(10),
                90000,
                150000,
                actor=admin_user,
            )
        elif operation == "reserve":
            crear_reserva(cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()])
        else:
            comprar_tiquetes(
                cliente_con_billetera,
                vuelo_nacional.pk,
                "ECONOMICA",
                [traveler()],
                accepted_total="150000",
            )

    outcomes = concurrent(close_route, commercial)
    assert "ok" in outcomes
    assert all(
        result in {"ok", "invalid", "unauthorized_route", "flight_not_available_for_sale"}
        for result in outcomes
    ), outcomes
    route.refresh_from_db()
    vuelo_nacional.refresh_from_db()
    if not route.activa:
        assert not Reserva.objects.filter(estado="VIGENTE").exists()
    assert (
        vuelo_nacional.cupos_disponibles_economica
        == 125
        - Tiquete.objects.filter(estado="ACTIVO").count()
        - Reserva.objects.filter(estado="VIGENTE").count()
    )
    assert Wallet.objects.get(user=cliente_con_billetera).balance == Decimal(
        "2000000"
    ) - Compra.objects.count() * Decimal("150000")


@pytest.mark.django_db(transaction=True)
def test_password_reset_and_deactivation_are_serialized():
    root = root_user()
    admin = create_administrator(
        actor=root,
        data={"email": "race.admin@example.invalid", "password": PASSWORD},
        origin="127.0.0.1",
    )
    session = authenticated(admin)
    key = session.session.session_key
    from apps.users.administration_services import change_administrator_password

    outcomes = concurrent(
        lambda: change_administrator_password(
            actor=root,
            admin_id=admin.pk,
            password="AnotherSyntheticPassword2026!",
            origin="127.0.0.1",
        ),
        lambda: manage_administrator(
            actor=root,
            admin_id=admin.pk,
            action=AdministrationEvent.Action.DEACTIVATE,
            origin="127.0.0.1",
        ),
    )
    assert all(result in {"ok", "permission_denied"} for result in outcomes)
    admin.refresh_from_db()
    assert not admin.is_active
    assert not AccountSession.objects.filter(session_id=key).exists()
    assert session.get("/api/v1/auth/session/").json()["authenticated"] is False


@pytest.mark.django_db(transaction=True)
def test_real_purchase_vs_otp_withdrawal(vuelo_nacional, cliente_con_billetera):
    from apps.wallets.payment_services import (
        confirm_withdrawal,
        register_method,
        request_withdrawal_challenge,
        withdrawal_otp_code,
    )
    from apps.wallets.services import retirar

    owner = cliente_con_billetera
    wallet = Wallet.objects.get(user=owner)
    retirar(wallet.pk, Decimal("1700000"))
    method = register_method(
        actor=owner,
        data={
            "tipo": "CUENTA_BANCARIA",
            "numero": "0021002100",
            "titular": "Ana Prueba",
            "entidad": "Banco simulado",
        },
    )
    challenge = request_withdrawal_challenge(actor=owner, method_id=method.pk, amount="250000")
    code = withdrawal_otp_code(challenge)
    outcomes = concurrent(
        lambda: comprar_tiquetes(
            owner, vuelo_nacional.pk, "ECONOMICA", [traveler()], accepted_total="150000"
        ),
        lambda: confirm_withdrawal(
            actor=owner,
            challenge_id=challenge.pk,
            method_id=method.pk,
            amount="250000",
            code=code,
            key="real-race",
        ),
    )
    assert outcomes.count("ok") == 1, outcomes
    assert outcomes.count("insufficient_wallet_balance") == 1, outcomes
    wallet.refresh_from_db()
    assert wallet.balance in {Decimal("150000"), Decimal("50000")}
    assert Tiquete.objects.count() == Compra.objects.count()
    assert wallet.movimientos.filter(tipo="COMPRA").count() == Compra.objects.count()


@pytest.mark.django_db
def test_rescheduling_revalidates_adult_groups(
    catalogo, admin_user, cliente_con_billetera, monkeypatch
):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    clock = datetime(2030, 6, 1, 12, tzinfo=ZoneInfo("America/Bogota"))
    monkeypatch.setattr(timezone, "now", lambda: clock)
    origin = Ciudad.objects.get(nombre="Bogotá")
    destination = Ciudad.objects.get(nombre="Pereira")
    flight = programar_vuelo(
        origin.pk, destination.pk, date(2030, 6, 5), time(12), 90000, 150000, actor=admin_user
    )
    child = traveler("PAID-CHILD", "2012-06-03")
    purchase = comprar_tiquetes(
        cliente_con_billetera, flight.pk, "ECONOMICA", [child], accepted_total="90000"
    )
    reservation = crear_reserva(
        cliente_con_billetera, flight.pk, "ECONOMICA", [traveler("RESERVED-CHILD", "2012-06-03")]
    )
    editar_vuelo(
        flight.pk, fecha_salida=date(2030, 6, 2), actor=admin_user, motivo="Ajuste de fecha"
    )
    reservation.refresh_from_db()
    assert reservation.estado == "CANCELADA"
    ticket = Tiquete.objects.get(compra=purchase)
    assert ticket.estado == "PENDIENTE_RESOLUCION"
    assert ticket.cancellation_resolution.cause == "RESCHEDULING"
    flight.refresh_from_db()
    assert flight.cupos_disponibles_economica == 125


@pytest.mark.django_db(transaction=True)
def test_last_capacity_purchase_vs_reservation(vuelo_nacional, cliente_con_billetera):
    def customer(index):
        return User.objects.create_user(
            email=f"capacity-{index}@example.invalid",
            password=None,
            role="CLIENTE",
            is_email_verified=True,
            username=f"capacity-{index}",
            first_name="Ana",
            last_name="Prueba",
            document_number=f"CAP-{index}",
            birth_date="1990-01-01",
            birth_place="Bogotá",
            gender="F",
        )

    # Real live reservation claims fill 124 economy places without corrupting capacity.
    for index in range(25):
        owner = customer(index)
        people = 5 if index < 24 else 4
        crear_reserva(
            owner,
            vuelo_nacional.pk,
            "ECONOMICA",
            [traveler(f"FILL-{index}-{person}") for person in range(people)],
        )
    competitor = customer(25)
    vuelo_nacional.refresh_from_db()
    assert vuelo_nacional.cupos_disponibles_economica == 1
    outcomes = concurrent(
        lambda: comprar_tiquetes(
            cliente_con_billetera,
            vuelo_nacional.pk,
            "ECONOMICA",
            [traveler("LAST-PAID")],
            accepted_total="150000",
        ),
        lambda: crear_reserva(competitor, vuelo_nacional.pk, "ECONOMICA", [traveler("LAST-HELD")]),
    )
    assert outcomes.count("ok") == 1, outcomes
    assert outcomes.count("insufficient_seats") == 1, outcomes
    vuelo_nacional.refresh_from_db()
    assert vuelo_nacional.cupos_disponibles_economica == 0
    root_user()
    assert audit()["violations"] == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize(
    "corruption,code",
    [
        ("birth", "traveler_birth_date"),
        ("customer_birth", "account_birth_date"),
        ("wallet", "legacy_noncustomer_wallet"),
        ("inventory", "flight_inventory"),
        ("ticket", "ticket_seat_class"),
        ("purchase", "purchase_debit"),
        ("notification", "pending_boarding_pass"),
    ],
)
def test_audit_corrupted_records_are_not_repaired(
    corruption, code, vuelo_nacional, cliente_con_billetera, admin_user
):
    root_user()
    purchase = comprar_tiquetes(
        cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()], accepted_total="150000"
    )
    ticket = Tiquete.objects.get(compra=purchase)
    if corruption == "birth":
        from apps.sales.models import Viajero

        Viajero.objects.filter(pk=ticket.viajero_id).update(fecha_nacimiento=date(1800, 1, 1))
    elif corruption == "customer_birth":
        User.objects.filter(pk=cliente_con_billetera.pk).update(birth_date=None)
    elif corruption == "wallet":
        Wallet.objects.create(user=admin_user)
    elif corruption == "inventory":
        Vuelo.objects.filter(pk=vuelo_nacional.pk).update(cupos_disponibles_economica=123)
    elif corruption == "ticket":
        Tiquete.objects.filter(pk=ticket.pk).update(clase="PRIMERA_CLASE")
    elif corruption == "purchase":
        Compra.objects.filter(pk=purchase.pk).update(valor_pagado=Decimal("140000"))
    else:
        from apps.sales.models import JourneyNotification

        JourneyNotification.objects.create(
            ticket=ticket,
            boarding_pass=True,
            recipient="synthetic@example.invalid",
            subject="Synthetic",
        )
    stream = io.StringIO()
    with pytest.raises(CommandError):
        call_command("audit_integrity", "--json", stdout=stream)
    report = json.loads(stream.getvalue())
    assert any(item["code"] == code for item in report["findings"]), report
    assert "synthetic@example" not in stream.getvalue()
    assert Tiquete.objects.filter(pk=ticket.pk).exists()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "text,field",
    [
        ("viajar de Pereira o desde Medellín a Bogotá", "origen_id"),
        ("viajar económica y primera clase", "clase"),
        ("viajar solo ida e ida y vuelta", "tipo_trayecto"),
    ],
)
def test_chatbot_conflicting_entities(text, field, catalogo):
    from apps.chatbot.entities import extract
    from apps.flights.models import Ciudad

    values, errors, _ = extract(text, list(Ciudad.objects.all()))
    assert field in errors
    assert field not in values


@pytest.mark.django_db
def test_completed_flight_late_pdf_is_historical_work_not_current_inventory(
    vuelo_nacional, cliente_con_billetera, admin_user, monkeypatch
):
    from apps.flights.operations import complete_flight
    from apps.sales.checkin import confirm_checkin

    root_user()
    clock = [vuelo_nacional.salida_utc - timedelta(hours=12)]
    monkeypatch.setattr(timezone, "now", lambda: clock[0])
    purchase = comprar_tiquetes(
        cliente_con_billetera, vuelo_nacional.pk, "ECONOMICA", [traveler()], accepted_total="150000"
    )
    confirm_checkin([purchase.tiquetes.get().pk], actor=cliente_con_billetera)
    clock[0] = vuelo_nacional.llegada_utc + timedelta(hours=1)
    complete_flight(admin_user, vuelo_nacional.pk)
    report = audit()
    assert report["violations"] == 0
    assert any(
        item["code"] == "overdue_boarding_pass_notification" and item["severity"] == "warning"
        for item in report["findings"]
    )
