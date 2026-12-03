from django.conf import settings
from django.db import models
from django.utils import timezone


class Conversation(models.Model):
    class Status(models.TextChoices):
        ABIERTA = "ABIERTA", "Abierta"
        RESPONDIDA = "RESPONDIDA", "Respondida"
        CERRADA = "CERRADA", "Cerrada"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="conversaciones",
    )
    asunto = models.CharField(max_length=120)
    vuelo = models.ForeignKey(
        "flights.Vuelo",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="conversaciones",
    )
    estado = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ABIERTA,
        db_index=True,
    )
    creada_en = models.DateTimeField(default=timezone.now)
    actualizada_en = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        verbose_name = "Conversación"
        verbose_name_plural = "Conversaciones"
        ordering = ["-actualizada_en", "-pk"]

    def __str__(self):
        return f"Conversación #{self.pk}: {self.asunto} ({self.estado})"


class Message(models.Model):
    conversacion = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="mensajes",
    )
    remitente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="mensajes_enviados",
    )
    contenido = models.TextField()
    enviado_en = models.DateTimeField(default=timezone.now)
    leido_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Mensaje"
        verbose_name_plural = "Mensajes"
        ordering = ["enviado_en", "pk"]


class MessageReplyNotification(models.Model):
    """Outbox persistente de aviso por correo cuando un administrador responde un hilo (HU-019)."""

    mensaje = models.OneToOneField(
        Message,
        on_delete=models.CASCADE,
        related_name="notificacion_respuesta",
    )
    recipient = models.EmailField()
    created_at = models.DateTimeField(default=timezone.now)
    sent_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveIntegerField(default=0)
    next_attempt_at = models.DateTimeField(default=timezone.now, db_index=True)
    lease_until = models.DateTimeField(null=True, blank=True)
    lease_id = models.UUIDField(null=True, blank=True)
    last_error = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ["created_at", "pk"]
