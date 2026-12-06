"""Servicios transaccionales y outbox de mensajería con administradores (HU-019)."""

from datetime import timedelta
from uuid import uuid4

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.flights.models import Vuelo
from config.email_backends.retry import provider_retry_delay

from .models import Conversation, Message, MessageReplyNotification


def messaging_actor_required(actor):
    if not (actor and actor.is_authenticated and actor.is_active):
        raise PermissionDenied("Debes iniciar sesión para usar la mensajería.")
    if actor.role not in {"CLIENTE", "ADMINISTRADOR"}:
        raise PermissionDenied("Este rol no participa en la mensajería con administradores.")


@transaction.atomic
def create_conversation(*, actor, asunto: str, contenido: str, vuelo_id: int | None = None):
    messaging_actor_required(actor)
    if actor.role != "CLIENTE":
        raise PermissionDenied("Solo los clientes pueden abrir nuevas conversaciones de consulta.")

    clean_subject = (asunto or "").strip()
    clean_body = (contenido or "").strip()
    if not clean_subject:
        raise ValidationError({"asunto": "Ingresa el asunto de tu consulta."})
    if not clean_body:
        raise ValidationError({"contenido": "Escribe el contenido de tu mensaje."})

    flight = None
    if vuelo_id is not None:
        flight = Vuelo.objects.filter(pk=vuelo_id).first()
        if flight is None:
            raise ValidationError({"vuelo_id": "El vuelo indicado no existe."})

    now = timezone.now()
    conv = Conversation.objects.create(
        usuario=actor,
        asunto=clean_subject,
        vuelo=flight,
        estado=Conversation.Status.ABIERTA,
        creada_en=now,
        actualizada_en=now,
    )
    Message.objects.create(
        conversacion=conv,
        remitente=actor,
        contenido=clean_body,
        enviado_en=now,
    )
    return conv


@transaction.atomic
def get_conversation_detail(*, actor, conversation_id: int) -> Conversation:
    messaging_actor_required(actor)
    qs = Conversation.objects.select_related(
        "usuario", "vuelo__ruta__origen", "vuelo__ruta__destino"
    )
    if actor.role == "CLIENTE":
        qs = qs.filter(usuario=actor)

    conv = qs.filter(pk=conversation_id).first()
    if conv is None:
        raise NotFound("La conversación solicitada no existe o no tienes acceso a ella.")

    now = timezone.now()
    if actor.role == "CLIENTE":
        conv.mensajes.filter(remitente__role="ADMINISTRADOR", leido_en__isnull=True).update(
            leido_en=now
        )
    else:
        conv.mensajes.exclude(remitente__role="ADMINISTRADOR").filter(leido_en__isnull=True).update(
            leido_en=now
        )
    return conv


@transaction.atomic
def send_conversation_message(*, actor, conversation_id: int, contenido: str) -> Message:
    messaging_actor_required(actor)
    clean_body = (contenido or "").strip()
    if not clean_body:
        raise ValidationError({"contenido": "El mensaje no puede estar vacío."})

    qs = Conversation.objects.select_for_update().select_related("usuario")
    if actor.role == "CLIENTE":
        qs = qs.filter(usuario=actor)

    conv = qs.filter(pk=conversation_id).first()
    if conv is None:
        raise NotFound("La conversación solicitada no existe o no tienes acceso a ella.")
    if conv.estado == Conversation.Status.CERRADA:
        raise ValidationError({"contenido": "Esta conversación se encuentra cerrada."})

    now = timezone.now()
    msg = Message.objects.create(
        conversacion=conv,
        remitente=actor,
        contenido=clean_body,
        enviado_en=now,
    )

    if actor.role == "ADMINISTRADOR":
        conv.estado = Conversation.Status.RESPONDIDA
        conv.actualizada_en = now
        conv.save(update_fields=["estado", "actualizada_en"])
        if conv.usuario.email:
            MessageReplyNotification.objects.create(
                mensaje=msg,
                recipient=conv.usuario.email,
                created_at=now,
                next_attempt_at=now,
            )
    else:
        conv.estado = Conversation.Status.ABIERTA
        conv.actualizada_en = now
        conv.save(update_fields=["estado", "actualizada_en"])

    return msg


def process_message_notifications(*, batch_size: int = 100):
    """Outbox persistente para avisar al usuario cuando un administrador responde (HU-019)."""
    if transaction.get_connection().in_atomic_block:
        raise RuntimeError("Procesa el correo después del commit, fuera de una transacción.")
    sent = failed = 0
    for _ in range(batch_size):
        now = timezone.now()
        lease_id = uuid4()
        with transaction.atomic():
            job = (
                MessageReplyNotification.objects.select_for_update(skip_locked=True, of=("self",))
                .select_related("mensaje__conversacion")
                .filter(
                    sent_at__isnull=True,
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
            job.attempts += 1
            job.save(update_fields=["lease_id", "lease_until", "attempts"])

        conv = job.mensaje.conversacion
        retry_delay = 0
        try:
            result = send_mail(
                f"Nueva respuesta de soporte: {conv.asunto}",
                (
                    f'Un administrador de Alas respondió tu conversación "{conv.asunto}":\n\n'
                    f"{job.mensaje.contenido}\n\n"
                    "Ingresa a la sección de Mensajes en tu cuenta para consultar el hilo completo."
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
            current = MessageReplyNotification.objects.select_for_update().get(pk=job.pk)
            if current.lease_id != lease_id:
                continue
            current.lease_until = current.lease_id = None
            current.last_error = "" if delivered else "mail_unavailable"
            if delivered:
                current.sent_at = timezone.now()
            else:
                delay = min(600, 30 * 2 ** min(current.attempts - 1, 4))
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
