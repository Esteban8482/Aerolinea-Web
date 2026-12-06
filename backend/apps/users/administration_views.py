from django.db import transaction
from django.db.models import Q
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import OpenApiExample, OpenApiParameter, extend_schema
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from apps.users.root_access import APIView, GenericAPIView

from .administration_serializers import (
    AdministratorCreatedSerializer,
    AdministratorCreateSerializer,
    AdministratorPasswordChangeSerializer,
    AdministratorQuerySerializer,
    AdministratorSerializer,
    AdministratorStatusSerializer,
    AdministratorUpdateSerializer,
    RootPasswordResultSerializer,
    RootPasswordSerializer,
)
from .administration_services import (
    CREATE_PER_ORIGIN,
    CREATE_PER_ROOT,
    ROOT_PASSWORD_PER_ORIGIN,
    ROOT_PASSWORD_WINDOW,
    administration_event,
    change_administrator_password,
    change_root_password,
    create_administrator,
    deny_root_action,
    manage_administrator,
    root_user,
)
from .limits import consume_limit, request_origin
from .models import AdministrationEvent, User
from .permissions import IsRoot
from .serializers import RegistrationErrorSerializer
from .views import CSRF_HEADER

ERRORS = {code: RegistrationErrorSerializer for code in [400, 403, 409, 415, 429, 500]}


@method_decorator(csrf_protect, name="dispatch")
class AdministratorsView(GenericAPIView):
    permission_classes = [IsRoot]
    parser_classes = [JSONParser]
    serializer_class = AdministratorSerializer
    queryset = (
        User.objects.filter(role=User.Role.ADMINISTRADOR)
        .only("id", "email", "first_name", "last_name", "document_number", "role")
        .order_by("pk")
    )

    def get_queryset(self):
        query = AdministratorQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        params = query.validated_data
        queryset = User.objects.filter(role=User.Role.ADMINISTRADOR).order_by("pk")
        if params["active"] != "all":
            queryset = queryset.filter(is_active=params["active"] == "true")
        if params.get("q"):
            value = params["q"]
            queryset = queryset.filter(
                Q(email__icontains=value)
                | Q(first_name__icontains=value)
                | Q(last_name__icontains=value)
                | Q(document_number__icontains=value)
            )
        return queryset

    @property
    def administration_action(self):
        return (
            AdministrationEvent.Action.LIST
            if self.request.method == "GET"
            else AdministrationEvent.Action.CREATE
        )

    @extend_schema(
        responses={200: AdministratorSerializer(many=True), 403: RegistrationErrorSerializer},
        parameters=[AdministratorQuerySerializer],
        tags=["Administradores"],
        description="Solo ROOT activo. Lista paginada de administradores (20 por página), "
        "sin contraseñas, tokens, privilegios técnicos ni datos de clientes. "
        "No renueva el plazo de inactividad de HU-008.",
    )
    def get(self, request):
        allowed = False
        with transaction.atomic():
            if root_user(request.user, lock=True) is not None:
                allowed = True
                page = self.paginate_queryset(self.get_queryset())
                response = self.get_paginated_response(
                    AdministratorSerializer(page, many=True).data
                )
        if not allowed:
            deny_root_action(
                request.user, action=AdministrationEvent.Action.LIST, origin=request_origin(request)
            )
        return response

    @extend_schema(
        request=AdministratorCreateSerializer,
        responses={201: AdministratorCreatedSerializer, **ERRORS},
        parameters=[CSRF_HEADER],
        tags=["Administradores"],
        description="Solo ROOT activo, independientemente de staff/superuser o verificación. "
        "Correo y contraseña inicial obligatorios; "
        "los datos opcionales del perfil se validan al suministrarlos. "
        "Rol ADMINISTRADOR fijado por servidor. Máximo 10 solicitudes por ROOT/hora "
        "y 20/origen/hora; "
        "429 con Retry-After. Cuenta, aviso y auditoría atómicos; sin billetera comercial. "
        "No envía la contraseña por correo ni marca el correo como verificado. "
        "Correo duplicado: 409 email_already_registered; contraseña inválida: 400 invalid.",
        examples=[
            OpenApiExample(
                "Alta de prueba",
                request_only=True,
                value={
                    "email": "admin@example.invalid",
                    "first_name": "Persona",
                    "last_name": "De Prueba",
                    "document_number": "000TEST009",
                    "phone": "3001234567",
                    "password": "CONTRASEÑA-SINTÉTICA",
                },
            )
        ],
    )
    def post(self, request):
        origin = request_origin(request)
        consume_limit(scope="HU009.create_origin", subject=origin, maximum=CREATE_PER_ORIGIN)
        consume_limit(
            scope="HU009.create_root", subject=str(request.user.pk), maximum=CREATE_PER_ROOT
        )
        user = create_administrator(
            actor=request.user, data=request.data, origin=request_origin(request)
        )
        result = AdministratorSerializer(user).data
        result["delivery"] = "pending"
        return Response(result, status=201)


@method_decorator(csrf_protect, name="dispatch")
class RootPasswordView(APIView):
    permission_classes = [IsRoot]
    parser_classes = [JSONParser]
    administration_action = AdministrationEvent.Action.PASSWORD

    @extend_schema(
        request=RootPasswordSerializer,
        responses={200: RootPasswordResultSerializer, 401: RegistrationErrorSerializer, **ERRORS},
        parameters=[CSRF_HEADER],
        tags=["Administradores"],
        description="Solo contraseña del ROOT autenticado; no recibe ID de otro usuario. "
        "Exige clave actual, nueva y confirmación. Cinco fallos de clave actual/15 min "
        "bloquean los cambios 15 min sin bloquear login; 30 solicitudes/origen/15 min. "
        "401 current_password_invalid; 429 throttled y Retry-After. "
        "La validación local fallida conserva clave y sesiones. "
        "Un cambio correcto invalida todas las sesiones de ROOT, incluida la actual, "
        "en su siguiente petición. Sin login automático. "
        "Carrera con otro cambio: 409 credentials_changed. No renueva actividad.",
    )
    def post(self, request):
        origin = request_origin(request)
        consume_limit(
            scope="HU009.root_password_origin",
            subject=origin,
            maximum=ROOT_PASSWORD_PER_ORIGIN,
            window_seconds=ROOT_PASSWORD_WINDOW,
        )
        serializer = RootPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attrs = serializer.validated_data
        change_root_password(
            actor=request.user,
            current_password=attrs["current_password"],
            password=attrs["password"],
            origin=origin,
        )
        return Response({"status": "password_changed"})


@method_decorator(csrf_protect, name="dispatch")
class AdministratorPasswordChangeView(APIView):
    permission_classes = [IsRoot]
    parser_classes = [JSONParser]
    administration_action = AdministrationEvent.Action.PASSWORD

    @extend_schema(
        request=AdministratorPasswordChangeSerializer,
        responses={200: RootPasswordResultSerializer, **ERRORS},
        parameters=[CSRF_HEADER],
        tags=["Administradores"],
        description=(
            "Solo ROOT activo. Permite actualizar la contraseña de un administrador existente."
        ),
    )
    def post(self, request):
        origin = request_origin(request)
        administrator_mutation_limit(request, "password")
        serializer = AdministratorPasswordChangeSerializer(data=request.data)
        validate_management_input(serializer, request, self.administration_action)
        attrs = serializer.validated_data
        change_administrator_password(
            actor=request.user,
            admin_id=attrs["admin_id"],
            password=attrs["password"],
            origin=origin,
        )
        return Response({"status": "password_changed"})


def validate_management_input(serializer, request, action):
    from rest_framework.exceptions import ValidationError

    try:
        serializer.is_valid(raise_exception=True)
    except ValidationError:
        administration_event(
            kind=AdministrationEvent.Kind.DENIED,
            action=action,
            actor=request.user,
            origin=request_origin(request),
        )
        raise


def administrator_mutation_limit(request, scope):
    consume_limit(
        scope="HU009." + scope + "_root", subject=str(request.user.pk), maximum=CREATE_PER_ROOT
    )
    consume_limit(
        scope="HU009." + scope + "_origin",
        subject=request_origin(request),
        maximum=CREATE_PER_ORIGIN,
    )


@method_decorator(csrf_protect, name="dispatch")
class AdministratorDetailView(APIView):
    permission_classes = [IsRoot]
    parser_classes = [JSONParser]
    administration_action = AdministrationEvent.Action.UPDATE

    @extend_schema(responses=AdministratorSerializer, tags=["Administradores"])
    def get(self, request, pk):
        from rest_framework.exceptions import NotFound

        admin = User.objects.filter(pk=pk, role=User.Role.ADMINISTRADOR).first()
        if admin is None:
            administration_event(
                kind=AdministrationEvent.Kind.DENIED,
                action=self.administration_action,
                actor=request.user,
                origin=request_origin(request),
            )
            raise NotFound()
        return Response(AdministratorSerializer(admin).data)

    @extend_schema(
        request=AdministratorUpdateSerializer,
        responses=AdministratorSerializer,
        tags=["Administradores"],
        parameters=[CSRF_HEADER],
    )
    def patch(self, request, pk):
        administrator_mutation_limit(request, "update")
        serializer = AdministratorUpdateSerializer(data=request.data)
        validate_management_input(serializer, request, self.administration_action)
        admin = manage_administrator(
            actor=request.user,
            admin_id=pk,
            data=serializer.validated_data,
            action=self.administration_action,
            origin=request_origin(request),
        )
        return Response(AdministratorSerializer(admin).data)


@method_decorator(csrf_protect, name="dispatch")
class AdministratorStatusView(APIView):
    @property
    def administration_action(self):
        return (
            AdministrationEvent.Action.REACTIVATE
            if self.kwargs.get("operation") == "reactivate"
            else AdministrationEvent.Action.DEACTIVATE
        )

    permission_classes = [IsRoot]
    parser_classes = [JSONParser]

    @extend_schema(
        operation_id="administrator_change_status",
        request=AdministratorStatusSerializer,
        responses=AdministratorSerializer,
        tags=["Administradores"],
        parameters=[
            CSRF_HEADER,
            OpenApiParameter(
                "operation", str, OpenApiParameter.PATH, enum=["deactivate", "reactivate"]
            ),
        ],
    )
    def post(self, request, pk, operation):
        from rest_framework.exceptions import NotFound

        actions = {
            "deactivate": AdministrationEvent.Action.DEACTIVATE,
            "reactivate": AdministrationEvent.Action.REACTIVATE,
        }
        if operation not in actions:
            raise NotFound()
        administrator_mutation_limit(request, operation)
        serializer = AdministratorStatusSerializer(data=request.data)
        validate_management_input(serializer, request, self.administration_action)
        admin = manage_administrator(
            actor=request.user,
            admin_id=pk,
            action=actions[operation],
            origin=request_origin(request),
        )
        return Response(AdministratorSerializer(admin).data)
