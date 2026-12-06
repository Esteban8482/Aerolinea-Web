"""Simulated funding: private instruments, owner checks and atomic, repeat-safe deposits."""

import hashlib
import json
import secrets
from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.crypto import salted_hmac
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from config.email_backends.retry import provider_retry_delay

from .models import MovimientoBilletera, PaymentMethod, Wallet, WithdrawalChallenge
from .services import InsufficientBalance, depositar, retirar

MAX_BALANCE = Decimal(
    "999999999999.99"
)  # Existing DecimalField storage capacity, not a banking limit.
MIN_DEPOSIT = Decimal("1000.00")  # Preserve the existing public API minimum.
MIN_WITHDRAWAL = Decimal("1000.00")
WITHDRAWAL_CODE_MINUTES = 10
WITHDRAWAL_MAX_ATTEMPTS = 5
WITHDRAWAL_SALT = "wallets.HU011.withdrawal-otp.v1"


def authorized_user(actor):
    if not (
        actor
        and actor.is_authenticated
        and actor.is_active
        and actor.is_email_verified
        and actor.role == "CLIENTE"
    ):
        raise PermissionDenied("Se requiere una cuenta activa con correo verificado.")


def validate_expiry(method):
    if method.tipo == PaymentMethod.Kind.CARD:
        today = timezone.localdate()
        if (method.anio_vencimiento, method.mes_vencimiento) < (today.year, today.month):
            raise ValidationError({"medio_pago_id": "La tarjeta está vencida."})


@transaction.atomic
def register_method(*, actor, data):
    from .serializers import PaymentMethodCreateSerializer

    authorized_user(actor)
    serializer = PaymentMethodCreateSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    # All funding/management paths lock wallet before instrument; no inventory lock.
    Wallet.objects.select_for_update().get(user=actor)
    attrs = dict(serializer.validated_data)
    number = attrs.pop("numero")
    if attrs["tipo"] == "TARJETA":
        brand = attrs["marca"]
        attrs["entidad"] = brand.title()
        if not attrs.get("alias"):
            attrs["alias"] = f"{brand.title()} •••• {number[-4:]}"
    digest = salted_hmac(
        "wallet-payment-number", f"{actor.pk}:{attrs['tipo']}:{number}", algorithm="sha256"
    ).hexdigest()
    existing = PaymentMethod.objects.filter(
        user=actor, tipo=attrs["tipo"], fingerprint=digest
    ).first()
    if existing:
        raise ValidationError(
            {"numero": "Este medio ya está registrado, incluso si fue desactivado."}
        )
    method = PaymentMethod(user=actor, fingerprint=digest, ultimos_cuatro=number[-4:], **attrs)
    validate_expiry(method)
    method.save()
    return method


@transaction.atomic
def manage_method(*, actor, method_id, alias=None, deactivate=False):
    authorized_user(actor)
    Wallet.objects.select_for_update().get(user=actor)
    method = PaymentMethod.objects.select_for_update().filter(pk=method_id, user=actor).first()
    if method is None:
        raise NotFound()
    if deactivate:
        method.activo = False
    elif alias is not None:
        method.alias = alias
    method.save(update_fields=["alias", "activo"])
    return method


@transaction.atomic
def deposit_from_method(*, actor, method_id, amount, key, reference="Dinero añadido"):
    from apps.sales.rules import money

    authorized_user(actor)
    if not isinstance(key, str) or not key.strip() or len(key) > 128:
        raise ValidationError({"Idempotency-Key": "Envía una clave de 1 a 128 caracteres."})
    amount = money(amount).quantize(Decimal("0.01"))
    if amount < MIN_DEPOSIT:
        raise ValidationError({"monto": "El depósito mínimo es 1000.00."})
    fingerprint = hashlib.sha256(
        json.dumps(
            [method_id, str(amount), reference], ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()
    wallet = Wallet.objects.select_for_update().get(user=actor)
    previous = MovimientoBilletera.objects.filter(wallet=wallet, idempotency_key=key).first()
    if previous:
        if previous.request_fingerprint != fingerprint:
            raise ValidationError({"Idempotency-Key": "La clave ya se usó con datos diferentes."})
        return wallet, previous
    method = PaymentMethod.objects.select_for_update().filter(pk=method_id, user=actor).first()
    if method is None:
        raise NotFound()
    if not method.activo:
        raise ValidationError({"medio_pago_id": "El medio fue desactivado."})
    validate_expiry(method)
    if wallet.balance + amount > MAX_BALANCE:
        raise ValidationError({"monto": "El saldo resultante excede la capacidad de la billetera."})
    movement = depositar(wallet.pk, amount, reference)
    movement.medio_pago = method
    movement.idempotency_key = key
    movement.request_fingerprint = fingerprint
    movement.save(update_fields=["medio_pago", "idempotency_key", "request_fingerprint"])
    wallet.refresh_from_db()
    return wallet, movement


def withdrawal_otp_code(challenge: WithdrawalChallenge) -> str:
    digest = salted_hmac(
        WITHDRAWAL_SALT,
        f"{challenge.pk}:{challenge.wallet_id}:{challenge.payment_method_id}:{challenge.valor}:{challenge.nonce.hex}",
        algorithm="sha256",
    ).digest()
    return f"{int.from_bytes(digest[:4], 'big') % 1_000_000:06d}"


@transaction.atomic
def request_withdrawal_challenge(
    *, actor, method_id: int, amount, reference: str = "Retiro a medio registrado"
) -> WithdrawalChallenge:
    from apps.sales.rules import money

    authorized_user(actor)
    amount = money(amount).quantize(Decimal("0.01"))
    if amount < MIN_WITHDRAWAL:
        raise ValidationError({"monto": "El retiro mínimo es 1000.00."})

    wallet = Wallet.objects.select_for_update().get(user=actor)
    if amount > wallet.balance:
        raise InsufficientBalance()

    method = PaymentMethod.objects.select_for_update().filter(pk=method_id, user=actor).first()
    if method is None:
        raise NotFound()
    if not method.activo:
        raise ValidationError({"medio_pago_id": "El medio fue desactivado."})
    validate_expiry(method)

    now = timezone.now()
    WithdrawalChallenge.objects.filter(
        wallet=wallet,
        consumed_at__isnull=True,
        superseded_at__isnull=True,
    ).update(superseded_at=now)

    return WithdrawalChallenge.objects.create(
        wallet=wallet,
        payment_method=method,
        valor=amount,
        referencia=reference.strip() or "Retiro a medio registrado",
        recipient=actor.email,
        created_at=now,
        expires_at=now + timedelta(minutes=WITHDRAWAL_CODE_MINUTES),
        next_attempt_at=now,
    )


def confirm_withdrawal(
    *,
    actor,
    challenge_id: int,
    method_id: int,
    amount,
    code: str,
    key: str,
    reference: str = "Retiro a medio registrado",
    origin: str = "",
):
    from apps.sales.events import audit
    from apps.sales.rules import money

    authorized_user(actor)
    if not isinstance(key, str) or not key.strip() or len(key) > 128:
        raise ValidationError({"Idempotency-Key": "Envía una clave de 1 a 128 caracteres."})
    amount = money(amount).quantize(Decimal("0.01"))
    if amount < MIN_WITHDRAWAL:
        raise ValidationError({"monto": "El retiro mínimo es 1000.00."})

    cleaned_code = (code or "").strip()
    if not (len(cleaned_code) == 6 and cleaned_code.isascii() and cleaned_code.isdigit()):
        raise ValidationError({"codigo": "Ingresa un código numérico de 6 dígitos."})

    normalized_ref = reference.strip() or "Retiro a medio registrado"
    fingerprint = hashlib.sha256(
        json.dumps(
            ["WITHDRAW", challenge_id, method_id, str(amount), normalized_ref],
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()

    # Check idempotent replay first before failing on already-consumed challenge
    with transaction.atomic():
        wallet = Wallet.objects.select_for_update().get(user=actor)
        previous = MovimientoBilletera.objects.filter(wallet=wallet, idempotency_key=key).first()
        if previous:
            if previous.request_fingerprint != fingerprint:
                raise ValidationError(
                    {"Idempotency-Key": "La clave ya se usó con datos diferentes."}
                )
            return wallet, previous

    # Validate 2FA challenge in its own transaction so failed attempts persist
    now = timezone.now()
    with transaction.atomic():
        wallet = Wallet.objects.select_for_update().get(user=actor)
        challenge = (
            WithdrawalChallenge.objects.select_for_update()
            .filter(pk=challenge_id, wallet=wallet)
            .first()
        )
        if challenge is None:
            raise NotFound("No existe la solicitud de retiro indicada.")
        if challenge.consumed_at is not None:
            raise ValidationError({"codigo": "Este código de verificación ya fue utilizado."})
        if challenge.superseded_at is not None:
            raise ValidationError(
                {"codigo": "Este código de verificación fue invalidado. Solicita uno nuevo."}
            )
        if now >= challenge.expires_at:
            raise ValidationError({"codigo": "El código de verificación está vencido."})
        if challenge.payment_method_id != method_id or challenge.valor != amount:
            raise ValidationError(
                {
                    "challenge_id": (
                        "El medio o el valor no coinciden con el código de verificación solicitado."
                    )
                }
            )
        expected = withdrawal_otp_code(challenge)
        code_ok = secrets.compare_digest(expected, cleaned_code)
        if not code_ok:
            challenge.validation_attempts += 1
            fields = ["validation_attempts"]
            if challenge.validation_attempts >= WITHDRAWAL_MAX_ATTEMPTS:
                challenge.superseded_at = now
                fields.append("superseded_at")
            challenge.save(update_fields=fields)

    if not code_ok:
        raise ValidationError({"codigo": "El código de verificación es incorrecto."})

    # Execute atomic debit and movement creation
    with transaction.atomic():
        wallet = Wallet.objects.select_for_update().get(user=actor)
        previous = MovimientoBilletera.objects.filter(wallet=wallet, idempotency_key=key).first()
        if previous:
            if previous.request_fingerprint != fingerprint:
                raise ValidationError(
                    {"Idempotency-Key": "La clave ya se usó con datos diferentes."}
                )
            return wallet, previous

        method = PaymentMethod.objects.select_for_update().filter(pk=method_id, user=actor).first()
        if method is None:
            raise NotFound()
        if not method.activo:
            raise ValidationError({"medio_pago_id": "El medio fue desactivado."})
        validate_expiry(method)

        challenge = WithdrawalChallenge.objects.select_for_update().get(
            pk=challenge_id, wallet=wallet
        )
        now = timezone.now()
        if challenge.consumed_at is not None or challenge.superseded_at is not None:
            raise ValidationError({"codigo": "Este código de verificación ya no está disponible."})
        if now >= challenge.expires_at:
            raise ValidationError({"codigo": "El código de verificación está vencido."})

        movement = retirar(wallet.pk, amount, normalized_ref)
        movement.medio_pago = method
        movement.idempotency_key = key
        movement.request_fingerprint = fingerprint
        movement.save(update_fields=["medio_pago", "idempotency_key", "request_fingerprint"])

        challenge.consumed_at = now
        challenge.save(update_fields=["consumed_at"])

        audit(
            actor,
            "wallet_withdrawal",
            movement,
            amount=str(amount),
            payment_method_id=method.pk,
            origin=origin,
        )
        wallet.refresh_from_db()
        return wallet, movement


def process_withdrawal_emails(*, batch_size: int = 100):
    """Outbox persistente para envío del código 2FA de retiro fuera de transacción."""
    if transaction.get_connection().in_atomic_block:
        raise RuntimeError("Procesa el correo después del commit, fuera de una transacción.")
    sent = failed = 0
    for _ in range(batch_size):
        now = timezone.now()
        lease_id = uuid4()
        with transaction.atomic():
            job = (
                WithdrawalChallenge.objects.select_for_update(skip_locked=True, of=("self",))
                .select_related("payment_method")
                .filter(
                    sent_at__isnull=True,
                    consumed_at__isnull=True,
                    superseded_at__isnull=True,
                    expires_at__gt=now,
                    next_attempt_at__lte=now,
                )
                .filter(Q(lease_until__isnull=True) | Q(lease_until__lte=now))
                .order_by("pk")
                .first()
            )
            if job is None:
                break
            job.lease_id = lease_id
            job.lease_until = now + timedelta(minutes=2)
            job.mail_attempts += 1
            job.save(update_fields=["lease_id", "lease_until", "mail_attempts"])

        otp = withdrawal_otp_code(job)
        masked = f"**** {job.payment_method.ultimos_cuatro}"
        retry_delay = 0
        try:
            result = send_mail(
                "Código de verificación para retiro de billetera",
                (
                    f"Tu código de segundo factor para retirar ${job.valor} COP "
                    f"hacia el medio {masked} es: {otp}\n"
                    f"Este código es de un solo uso y vence a las {job.expires_at.isoformat()}.\n"
                    "Si no solicitaste este retiro, ignora este mensaje."
                ),
                settings.DEFAULT_FROM_EMAIL,
                [job.recipient],
                fail_silently=False,
            )
            delivered = result == 1
        except Exception as error:
            retry_delay = provider_retry_delay(error)
            delivered = False

        with transaction.atomic():
            current = WithdrawalChallenge.objects.select_for_update().get(pk=job.pk)
            if current.lease_id != lease_id:
                continue
            current.lease_until = current.lease_id = None
            current.last_error = "" if delivered else "mail_unavailable"
            if delivered:
                current.sent_at = timezone.now()
            else:
                delay = min(600, 30 * 2 ** min(current.mail_attempts - 1, 4))
                current.next_attempt_at = timezone.now() + timedelta(
                    seconds=max(delay, retry_delay)
                )
            current.save(
                update_fields=[
                    "lease_until",
                    "lease_id",
                    "last_error",
                    "sent_at",
                    "next_attempt_at",
                ]
            )
        sent += int(delivered)
        failed += int(not delivered)
    return sent, failed
