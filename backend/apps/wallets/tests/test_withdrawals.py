from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier

import pytest
from django.core import mail
from django.db import close_old_connections, connections
from django.utils import timezone
from rest_framework.test import APIClient

from apps.reference.models import Country, Locality, Subdivision
from apps.sales.models import OperationAudit
from apps.users.models import User
from apps.wallets.models import MovimientoBilletera, Wallet, WithdrawalChallenge
from apps.wallets.payment_services import (
    confirm_withdrawal,
    deposit_from_method,
    manage_method,
    process_withdrawal_emails,
    register_method,
    request_withdrawal_challenge,
    withdrawal_otp_code,
)
from apps.wallets.services import debitar_para_compra

URL = "/api/v1/sales/wallet/"
pytestmark = pytest.mark.django_db


@pytest.fixture
def owner():
    user = User.objects.create_user(
        email="retiros.cliente@example.invalid",
        password="ClaveRetirosCliente2026!",
        role="CLIENTE",
        is_email_verified=True,
        username="cliente_retiros",
        first_name="Laura",
        last_name="Gómez",
        document_type="CC",
        document_number="1088999000",
        birth_date="1992-04-10",
        birth_place="Pereira",
        gender="F",
    )
    Wallet.objects.create(user=user)
    return user


@pytest.fixture
def method(owner):
    Country.objects.get_or_create(
        id=170, defaults={"code": "CO", "name": "Colombia", "search_text": "colombia"}
    )
    Subdivision.objects.get_or_create(
        id=1,
        defaults={
            "country_id": 170,
            "code": "RIS",
            "name": "Risaralda",
            "search_text": "risaralda",
        },
    )
    Locality.objects.get_or_create(
        id=1,
        defaults={
            "country_id": 170,
            "subdivision_id": 1,
            "name": "Pereira",
            "search_text": "pereira",
        },
    )
    method_obj = register_method(
        actor=owner,
        data={
            "tipo": "CUENTA_BANCARIA",
            "alias": "Ahorros prueba",
            "titular": "Laura Gómez",
            "entidad": "Banco Simulado",
            "numero": "000987654321",
        },
    )
    deposit_from_method(actor=owner, method_id=method_obj.pk, amount="500000.00", key="seed-dep-1")
    return method_obj


@pytest.fixture
def auth_client(owner):
    c = APIClient()
    c.force_authenticate(user=owner)
    return c


@pytest.mark.django_db(transaction=True)
def test_hu011_retiro_exitoso_con_segundo_factor_y_outbox(owner, method, auth_client):
    res_ch = auth_client.post(
        f"{URL}withdraw/challenge/",
        {"medio_pago_id": method.pk, "monto": "120000.00"},
        format="json",
    )
    assert res_ch.status_code == 202
    ch_data = res_ch.json()
    assert ch_data["destino_enmascarado"] == "**** 4321"
    challenge = WithdrawalChallenge.objects.get(pk=ch_data["challenge_id"])

    sent, failed = process_withdrawal_emails()
    assert (sent, failed) == (1, 0)
    assert len(mail.outbox) == 1
    otp = withdrawal_otp_code(challenge)
    assert otp in mail.outbox[0].body

    payload = {
        "challenge_id": challenge.pk,
        "medio_pago_id": method.pk,
        "monto": "120000.00",
        "codigo": otp,
    }
    res_w = auth_client.post(
        f"{URL}withdraw/",
        payload,
        format="json",
        HTTP_IDEMPOTENCY_KEY="withdraw-ok-1",
    )
    assert res_w.status_code == 200
    body = res_w.json()
    assert body["balance"] == "380000.00"
    assert body["withdrawal"]["tipo"] == "RETIRO"
    assert body["withdrawal"]["valor"] == "120000.00"
    assert body["withdrawal"]["saldo_resultante"] == "380000.00"
    assert body["withdrawal"]["medio_pago"]["numero_enmascarado"] == "**** 4321"
    assert OperationAudit.objects.filter(actor=owner, action="wallet_withdrawal").exists()

    # Reintento idempotente con la misma clave y payload no vuelve a descontar
    replay = auth_client.post(
        f"{URL}withdraw/",
        payload,
        format="json",
        HTTP_IDEMPOTENCY_KEY="withdraw-ok-1",
    )
    assert replay.status_code == 200
    assert replay.json()["balance"] == "380000.00"
    assert replay.json()["withdrawal"]["id"] == body["withdrawal"]["id"]
    assert MovimientoBilletera.objects.filter(tipo="RETIRO").count() == 1


def test_hu011_rechaza_saldo_insuficiente_en_solicitud_y_en_confirmacion(
    owner, method, auth_client
):
    # 1. Excede el saldo al solicitar código
    too_much = auth_client.post(
        f"{URL}withdraw/challenge/",
        {"medio_pago_id": method.pk, "monto": "600000.00"},
        format="json",
    )
    assert too_much.status_code == 400
    assert too_much.json()["code"] == "insufficient_wallet_balance"

    # 2. El saldo disminuye por una compra antes de confirmar el código 2FA
    ch = request_withdrawal_challenge(actor=owner, method_id=method.pk, amount="450000.00")
    otp = withdrawal_otp_code(ch)
    debitar_para_compra(owner.wallet.pk, Decimal("200000.00"), "Compra intermedia")

    res = auth_client.post(
        f"{URL}withdraw/",
        {
            "challenge_id": ch.pk,
            "medio_pago_id": method.pk,
            "monto": "450000.00",
            "codigo": otp,
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="withdraw-insufficient-after",
    )
    assert res.status_code == 400
    assert res.json()["code"] == "insufficient_wallet_balance"
    owner.wallet.refresh_from_db()
    assert owner.wallet.balance == Decimal("300000.00")


def test_hu011_rechaza_codigo_incorrecto_vencido_e_invalida_tras_intentos(
    owner, method, auth_client
):
    ch = request_withdrawal_challenge(actor=owner, method_id=method.pk, amount="50000.00")
    valid_otp = withdrawal_otp_code(ch)
    wrong_otp = "000000" if valid_otp != "000000" else "999999"

    for i in range(5):
        res = auth_client.post(
            f"{URL}withdraw/",
            {
                "challenge_id": ch.pk,
                "medio_pago_id": method.pk,
                "monto": "50000.00",
                "codigo": wrong_otp,
            },
            format="json",
            HTTP_IDEMPOTENCY_KEY=f"wrong-try-{i}",
        )
        assert res.status_code == 400

    ch.refresh_from_db()
    assert ch.validation_attempts == 5
    assert ch.superseded_at is not None

    # Incluso enviando el código correcto después de bloquearse debe fallar
    blocked = auth_client.post(
        f"{URL}withdraw/",
        {
            "challenge_id": ch.pk,
            "medio_pago_id": method.pk,
            "monto": "50000.00",
            "codigo": valid_otp,
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="after-block",
    )
    assert blocked.status_code == 400

    # Código vencido
    ch_expired = request_withdrawal_challenge(actor=owner, method_id=method.pk, amount="50000.00")
    otp_exp = withdrawal_otp_code(ch_expired)
    WithdrawalChallenge.objects.filter(pk=ch_expired.pk).update(
        created_at=timezone.now() - timedelta(minutes=11),
        expires_at=timezone.now() - timedelta(seconds=5),
    )
    res_exp = auth_client.post(
        f"{URL}withdraw/",
        {
            "challenge_id": ch_expired.pk,
            "medio_pago_id": method.pk,
            "monto": "50000.00",
            "codigo": otp_exp,
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="expired-try",
    )
    assert res_exp.status_code == 400
    owner.wallet.refresh_from_db()
    assert owner.wallet.balance == Decimal("500000.00")


def test_hu011_bloquea_medio_desactivado_o_alteracion_de_monto(owner, method, auth_client):
    ch = request_withdrawal_challenge(actor=owner, method_id=method.pk, amount="50000.00")
    otp = withdrawal_otp_code(ch)

    # Intento de retirar un monto distinto con el mismo challenge
    tampered = auth_client.post(
        f"{URL}withdraw/",
        {
            "challenge_id": ch.pk,
            "medio_pago_id": method.pk,
            "monto": "400000.00",
            "codigo": otp,
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="tampered-amount",
    )
    assert tampered.status_code == 400

    # Si el medio se desactiva antes de confirmar el retiro
    manage_method(actor=owner, method_id=method.pk, deactivate=True)
    inactive = auth_client.post(
        f"{URL}withdraw/",
        {
            "challenge_id": ch.pk,
            "medio_pago_id": method.pk,
            "monto": "50000.00",
            "codigo": otp,
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="inactive-method",
    )
    assert inactive.status_code == 400


@pytest.mark.django_db(transaction=True)
def test_hu011_concurrencia_retiro_frente_a_compra_no_deja_saldo_negativo():
    user = User.objects.create_user(
        email="race.withdraw@example.invalid",
        password="ClaveSeguraRace2026!",
        role="CLIENTE",
        is_email_verified=True,
        username="race_w",
        first_name="Race",
        last_name="Test",
        document_type="CC",
        document_number="555666777",
        birth_date="1990-01-01",
        birth_place="Bogotá",
        gender="M",
    )
    wallet = Wallet.objects.create(user=user)
    method_obj = register_method(
        actor=user,
        data={
            "tipo": "CUENTA_BANCARIA",
            "alias": "Cuenta Race",
            "titular": "Race Test",
            "entidad": "Banco",
            "numero": "1234567890",
        },
    )
    deposit_from_method(actor=user, method_id=method_obj.pk, amount="300000.00", key="race-seed")
    ch = request_withdrawal_challenge(actor=user, method_id=method_obj.pk, amount="250000.00")
    otp = withdrawal_otp_code(ch)

    barrier = Barrier(2)

    def run_withdraw():
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            confirm_withdrawal(
                actor=user,
                challenge_id=ch.pk,
                method_id=method_obj.pk,
                amount="250000.00",
                code=otp,
                key="race-w-key",
            )
            return "ok"
        except Exception as exc:
            return type(exc).__name__
        finally:
            connections.close_all()

    def run_purchase_debit():
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            debitar_para_compra(wallet.pk, Decimal("250000.00"), "Compra concurrente")
            return "ok"
        except Exception as exc:
            return type(exc).__name__
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda fn: fn(), [run_withdraw, run_purchase_debit]))

    assert outcomes.count("ok") == 1
    assert outcomes.count("InsufficientBalance") == 1
    wallet.refresh_from_db()
    assert wallet.balance == Decimal("50000.00")
