from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.users.serializers import StrictSerializer

from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    remitente_id = serializers.IntegerField(read_only=True)
    remitente_nombre = serializers.SerializerMethodField()
    remitente_rol = serializers.CharField(source="remitente.role", read_only=True)
    es_administrador = serializers.SerializerMethodField()

    def get_remitente_nombre(self, obj) -> str:
        user = obj.remitente
        full = f"{user.first_name} {user.last_name}".strip()
        if user.role == "ADMINISTRADOR":
            return full or "Equipo de Administración Alas"
        return full or user.username or user.email or f"Usuario #{user.pk}"

    def get_es_administrador(self, obj) -> bool:
        return obj.remitente.role == "ADMINISTRADOR"

    class Meta:
        model = Message
        fields = [
            "id",
            "remitente_id",
            "remitente_nombre",
            "remitente_rol",
            "es_administrador",
            "contenido",
            "enviado_en",
            "leido_en",
        ]


class ConversationSummarySerializer(serializers.ModelSerializer):
    usuario_id = serializers.IntegerField(read_only=True)
    usuario_nombre = serializers.SerializerMethodField()
    usuario_correo = serializers.EmailField(source="usuario.email", read_only=True)
    codigo_vuelo = serializers.SerializerMethodField()
    ultimo_mensaje = serializers.SerializerMethodField()
    mensajes_sin_leer = serializers.SerializerMethodField()

    def get_usuario_nombre(self, obj) -> str:
        u = obj.usuario
        return f"{u.first_name} {u.last_name}".strip() or u.username or u.email or ""

    def get_codigo_vuelo(self, obj) -> str | None:
        return obj.vuelo.codigo_vuelo if obj.vuelo_id and obj.vuelo else None

    def get_ultimo_mensaje(self, obj) -> str:
        msgs = list(obj.mensajes.all())
        return msgs[-1].contenido[:120] if msgs else ""

    def get_mensajes_sin_leer(self, obj) -> int:
        request = self.context.get("request")
        actor = getattr(request, "user", None)
        msgs = list(obj.mensajes.all())
        if not actor or not actor.is_authenticated:
            return 0
        if actor.role == "CLIENTE":
            return sum(
                1 for m in msgs if m.remitente.role == "ADMINISTRADOR" and m.leido_en is None
            )
        return sum(1 for m in msgs if m.remitente.role != "ADMINISTRADOR" and m.leido_en is None)

    class Meta:
        model = Conversation
        fields = [
            "id",
            "asunto",
            "estado",
            "vuelo",
            "codigo_vuelo",
            "usuario_id",
            "usuario_nombre",
            "usuario_correo",
            "creada_en",
            "actualizada_en",
            "ultimo_mensaje",
            "mensajes_sin_leer",
        ]


class ConversationDetailSerializer(ConversationSummarySerializer):
    mensajes = MessageSerializer(many=True, read_only=True)

    @extend_schema_field(MessageSerializer(many=True))
    def get_mensajes(self, obj):
        return MessageSerializer(obj.mensajes.all(), many=True).data

    class Meta(ConversationSummarySerializer.Meta):
        fields = [*ConversationSummarySerializer.Meta.fields, "mensajes"]


class CreateConversationSerializer(StrictSerializer):
    asunto = serializers.CharField(max_length=120)
    contenido = serializers.CharField(max_length=4000)
    vuelo_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class CreateMessageSerializer(StrictSerializer):
    contenido = serializers.CharField(max_length=4000)
