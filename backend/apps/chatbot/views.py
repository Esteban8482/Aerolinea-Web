from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import ParseError
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.users.limits import consume_limit, request_origin
from apps.users.root_access import APIView
from apps.users.views import CSRF_HEADER

from .constants import CHATBOT_SESSION_KEY
from .dialogue import load_state, new_state
from .policies import check_role
from .serializers import ChatResponseSerializer, MessageRequestSerializer, ResetRequestSerializer
from .services import process, welcome


@method_decorator(csrf_protect, name="dispatch")
class ChatView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        check_role(request.user)
        if int(request.META.get("CONTENT_LENGTH") or 0) > 4096:
            raise ParseError("La solicitud supera el tamaño permitido.")

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "private, no-store"
        return response

    def state(self, request):
        owner = str(request.user.pk) if request.user.is_authenticated else "anonymous"
        return load_state(request.session.get(CHATBOT_SESSION_KEY), owner)

    def limit(self, request, reset=False):
        if not request.session.session_key:
            request.session.create()
        consume_limit(
            scope="chatbot_reset_session" if reset else "chatbot_message_session",
            subject=request.session.session_key,
            maximum=10 if reset else 30,
            window_seconds=60,
        )
        if not reset:
            consume_limit(
                scope="chatbot_message_origin",
                subject=request_origin(request),
                maximum=120,
                window_seconds=60,
            )

    def reply(self, request, state, result):
        serializer = ChatResponseSerializer(data=result)
        serializer.is_valid(raise_exception=True)
        request.session[CHATBOT_SESSION_KEY] = state
        return Response(serializer.data)


class OptionsView(ChatView):
    @extend_schema(responses=ChatResponseSerializer)
    def get(self, request):
        state = self.state(request)
        return self.reply(request, state, welcome(state, request.user))


class MessageView(ChatView):
    @extend_schema(
        request=MessageRequestSerializer, responses=ChatResponseSerializer, parameters=[CSRF_HEADER]
    )
    def post(self, request):
        self.limit(request)
        serializer = MessageRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        state = self.state(request)
        return self.reply(request, state, process(state, serializer.validated_data, request.user))


class ResetView(ChatView):
    @extend_schema(
        request=ResetRequestSerializer, responses=ChatResponseSerializer, parameters=[CSRF_HEADER]
    )
    def post(self, request):
        self.limit(request, reset=True)
        serializer = ResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        old = self.state(request)
        state = new_state(old["owner"])
        return self.reply(request, state, welcome(state, request.user))
