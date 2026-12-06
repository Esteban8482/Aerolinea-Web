from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.limits import consume_limit, request_origin
from apps.users.root_access import APIView

from .models import Conversation
from .serializers import (
    ConversationDetailSerializer,
    ConversationSummarySerializer,
    CreateConversationSerializer,
    CreateMessageSerializer,
    MessageSerializer,
)
from .services import (
    create_conversation,
    get_conversation_detail,
    messaging_actor_required,
    send_conversation_message,
)


class ConversationsView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "estado",
                str,
                OpenApiParameter.QUERY,
                required=False,
                description="Filtra por estado (ABIERTA, RESPONDIDA, CERRADA).",
            )
        ],
        responses={200: ConversationSummarySerializer(many=True)},
        description=(
            "Lista los hilos de conversación propios (Cliente) o pendientes de "
            "atención (Administrador)."
        ),
    )
    def get(self, request):
        messaging_actor_required(request.user)
        qs = (
            Conversation.objects.select_related("usuario", "vuelo")
            .prefetch_related("mensajes__remitente")
            .order_by("-actualizada_en", "-pk")
        )
        if request.user.role == "CLIENTE":
            qs = qs.filter(usuario=request.user)
        estado = (request.query_params.get("estado") or "").strip().upper()
        if estado:
            qs = qs.filter(estado=estado)
        return Response(
            ConversationSummarySerializer(qs, many=True, context={"request": request}).data
        )

    @extend_schema(
        request=CreateConversationSerializer,
        responses={201: ConversationDetailSerializer},
        description="Crea un nuevo hilo de conversación con los administradores (HU-019).",
    )
    def post(self, request):
        messaging_actor_required(request.user)
        consume_limit(scope="msg_thread_origin", subject=request_origin(request), maximum=30)
        serializer = CreateConversationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        conv = create_conversation(actor=request.user, **serializer.validated_data)
        conv = (
            Conversation.objects.select_related("usuario", "vuelo")
            .prefetch_related("mensajes__remitente")
            .get(pk=conv.pk)
        )
        return Response(
            ConversationDetailSerializer(conv, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ConversationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={200: ConversationDetailSerializer},
        description=(
            "Obtiene los mensajes del hilo ordenados por fecha y marca recibidos como leídos."
        ),
    )
    def get(self, request, pk: int):
        conv = get_conversation_detail(actor=request.user, conversation_id=pk)
        conv = (
            Conversation.objects.select_related("usuario", "vuelo")
            .prefetch_related("mensajes__remitente")
            .get(pk=conv.pk)
        )
        return Response(ConversationDetailSerializer(conv, context={"request": request}).data)


class ConversationMessagesView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=CreateMessageSerializer,
        responses={201: MessageSerializer},
        description="Envía un mensaje o respuesta dentro de un hilo existente (HU-019).",
    )
    def post(self, request, pk: int):
        messaging_actor_required(request.user)
        consume_limit(scope="msg_reply_origin", subject=request_origin(request), maximum=60)
        serializer = CreateMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        msg = send_conversation_message(
            actor=request.user,
            conversation_id=pk,
            contenido=serializer.validated_data["contenido"],
        )
        return Response(MessageSerializer(msg).data, status=status.HTTP_201_CREATED)
