from django.conf import settings
from django.http import HttpResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.parsers import JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.users.root_access import APIView

from .limits import (
    REGISTER_PER_ORIGIN,
    RESEND_INTERVAL_SECONDS,
    RESEND_PER_ACCOUNT,
    RESEND_PER_ORIGIN,
    consume_limit,
    request_origin,
)
from .policy import current_registration_policy
from .serializers import (
    CsrfSerializer,
    PolicySerializer,
    ProfileSerializer,
    ProfileUpdateSerializer,
    RegistrationErrorSerializer,
    RegistrationResultSerializer,
    RegistrationSerializer,
    ResendResultSerializer,
    ResendSerializer,
    VerificationResultSerializer,
    VerificationSerializer,
)
from .services import confirm_email, register_customer, resend_verification, update_user_profile

CSRF_HEADER = OpenApiParameter(
    "X-CSRFToken",
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="Token de GET /api/v1/auth/csrf/; enviar también su cookie csrftoken.",
)


class CsrfView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CsrfSerializer}, auth=[], tags=["Registro"])
    def get(self, request):
        return Response({"csrf_token": get_token(request)})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [JSONParser, MultiPartParser]

    @extend_schema(
        request=RegistrationSerializer,
        responses={
            201: RegistrationResultSerializer,
            **{code: RegistrationErrorSerializer for code in [400, 403, 409, 415, 429, 500, 503]},
        },
        parameters=[CSRF_HEADER],
        auth=[],
        tags=["Registro"],
        description="Alta sin sesión automática; "
        "máximo 10 solicitudes por origen en una hora móvil. "
        "Obtén política vigente con GET /api/v1/auth/registration-policy/. "
        "JSON sin imagen o multipart/form-data con image opcional JPEG/PNG/WebP, "
        "hasta 2 MiB y 4096×4096. Producción requiere política aprobada. "
        "Configuración ausente: 503 registration_unavailable. Contraseña inválida: 400 invalid. "
        "Validación local de Django, sin servicio externo de contraseñas. "
        "Límite excedido: 429 con Retry-After.",
    )
    def post(self, request):
        current_registration_policy()
        consume_limit(
            scope="register_origin", subject=request_origin(request), maximum=REGISTER_PER_ORIGIN
        )
        register_customer(data=request.data)
        return Response({"status": "unverified", "delivery": "pending"}, status=201)


class RegistrationPolicyView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        responses={200: PolicySerializer, 503: RegistrationErrorSerializer},
        auth=[],
        tags=["Registro"],
        description="Referencia y versión determinadas por el servidor. "
        "El formulario debe mostrar el documento y enviar ambos valores sin alterarlos.",
    )
    def get(self, request):
        return Response(current_registration_policy())


class TestPolicyDocumentView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(exclude=True)
    def get(self, request):
        if settings.REGISTRATION_PRODUCTION and request.path.endswith("/test-document/"):
            from rest_framework.exceptions import NotFound

            raise NotFound()
        return HttpResponse(
            """<!doctype html><html lang="es"><meta charset="utf-8">
<title>Política de Tratamiento de Datos Personales | Alas</title>
<style>body{font:17px/1.6 system-ui;color:#172b4d;max-width:850px;
margin:3rem auto;padding:1rem}h1,h2{color:#223b72}a{color:#244ca0}</style>
<h1>Política de Tratamiento de Datos Personales</h1><p>Versión 1.0</p>
<p>Alas es responsable del tratamiento de los datos personales recopilados mediante esta
plataforma, conforme a la Ley Estatutaria 1581 de 2012.</p>
<h2>Información y finalidades</h2><p>Recopilamos datos de identificación, nacimiento,
contacto, cuenta, pasajeros, contactos de emergencia, reservas, compras, medios de pago
identificados de forma parcial, movimientos y solicitudes de atención. Los usamos para
gestionar cuentas, identidad y contacto; reservas y compras de vuelos; identificación de
pasajeros; check-in y pasabordos; modificaciones y cancelaciones; soporte y notificaciones
operativas. Las noticias y promociones se envían cuando el usuario lo autoriza.</p>
<h2>Autorización</h2><p>Solicitamos autorización previa, expresa e informada para las
finalidades descritas. Al registrar información de pasajeros y contactos, debes contar
con la autorización correspondiente. Los datos de menores se tratan respetando sus derechos
y el interés superior, con autorización de su representante cuando corresponda.
La aceptación de esta política es independiente de la suscripción voluntaria a promociones.</p>
<h2>Derechos de los titulares</h2><p>Puedes conocer, actualizar y rectificar tus datos;
solicitar prueba de autorización e información sobre su uso; presentar quejas ante la
Superintendencia de Industria y Comercio; revocar la autorización o solicitar supresión
cuando proceda, y acceder gratuitamente a tus datos personales.</p>
<h2>Confidencialidad y seguridad</h2><p>Limitamos el acceso a las finalidades autorizadas
y aplicamos medidas de seguridad y confidencialidad para prevenir acceso, uso o alteración
no autorizados. Conservamos información durante el tiempo necesario para las finalidades
descritas y las obligaciones aplicables.</p>
<h2>Consultas y solicitudes</h2><p>Escribe a
<a href="mailto:alasaerolinea@gmail.com">alasaerolinea@gmail.com</a> para consultas,
rectificaciones, solicitudes de supresión o revocación. Indica tu solicitud y los datos
necesarios para verificar tu identidad, sin enviar contraseñas ni datos completos de tarjetas.</p>
<p>Referencia: <a href="https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981">
Ley Estatutaria 1581 de 2012</a>.</p></html>""",
            content_type="text/html; charset=utf-8",
        )


@method_decorator(csrf_protect, name="dispatch")
class ResendVerificationView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @extend_schema(
        request=ResendSerializer,
        responses={
            202: ResendResultSerializer,
            **{code: RegistrationErrorSerializer for code in [400, 403, 415, 429, 500]},
        },
        parameters=[CSRF_HEADER],
        auth=[],
        tags=["Registro"],
        description="Respuesta uniforme para correo desconocido, inactivo o verificado. "
        "Cuenta sin verificar: encola nuevo enlace e invalida los anteriores, sin crear cuenta "
        "ni billetera. Máximo 20 solicitudes por origen/hora móvil y 5 por correo/hora móvil; "
        "espera 60 segundos desde el envío inicial o último reenvío solicitado. "
        "Límites también para correos desconocidos/verificados. 429 con Retry-After.",
    )
    def post(self, request):
        consume_limit(
            scope="resend_origin", subject=request_origin(request), maximum=RESEND_PER_ORIGIN
        )
        serializer = ResendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        consume_limit(
            scope="resend_account",
            subject=email,
            maximum=RESEND_PER_ACCOUNT,
            interval=RESEND_INTERVAL_SECONDS,
        )
        resend_verification(email=email)
        return Response({"status": "requested"}, status=202)


@method_decorator(csrf_protect, name="dispatch")
class ConfirmEmailView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    @extend_schema(
        request=VerificationSerializer,
        responses={
            200: VerificationResultSerializer,
            **{code: RegistrationErrorSerializer for code in [400, 403, 409, 410, 415, 500]},
        },
        parameters=[CSRF_HEADER],
        auth=[],
        tags=["Registro"],
        description="Confirmación explícita por POST. Token inválido: 400 verification_invalid; "
        "vencido: 410 verification_expired; "
        "consumido o cuenta ya verificada: 409 verification_used. "
        "Una repetición conserva la cuenta verificada. No inicia sesión.",
    )
    def post(self, request):
        serializer = VerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        confirm_email(**serializer.validated_data)
        return Response({"status": "verified"})


def serialize_profile(user):
    balance = None if user.role != "CLIENTE" else "0.00"
    if user.role == "CLIENTE" and hasattr(user, "wallet"):
        balance = str(user.wallet.balance)
    return {
        "id": user.pk,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "document_number": user.document_number,
        "document_type": user.document_type,
        "birth_date": user.birth_date.isoformat() if user.birth_date else None,
        "birth_place": user.birth_place,
        "birth_city_id": user.birth_city_id,
        "phone": user.phone,
        "gender": user.gender,
        "role": user.role,
        "is_email_verified": user.is_email_verified,
        "wallet_balance": balance,
        "news_subscribed": user.news_subscribed,
        "suscrito_noticias_en": (
            user.suscrito_noticias_en.isoformat() if user.suscrito_noticias_en else None
        ),
        "has_profile_image": user.has_profile_image,
        "profile_complete": user.profile_complete,
    }


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser]

    @extend_schema(
        responses={
            200: ProfileSerializer,
            **{code: RegistrationErrorSerializer for code in [401, 403, 500]},
        },
        tags=["Perfil"],
        description="Obtiene los datos del usuario autenticado en la sesión actual.",
    )
    def get(self, request):
        return Response(serialize_profile(request.user))

    @extend_schema(
        request=ProfileUpdateSerializer,
        responses={
            200: ProfileSerializer,
            **{code: RegistrationErrorSerializer for code in [400, 401, 403, 415, 500]},
        },
        parameters=[CSRF_HEADER],
        tags=["Perfil"],
        description=(
            "Actualiza el perfil personal de CLIENTE o ADMINISTRADOR, imagen opcional "
            "validada y estado de suscripción a noticias."
        ),
    )
    def patch(self, request):
        updated = update_user_profile(actor=request.user, data=request.data)
        return Response(serialize_profile(updated))


class ProfileAvatarView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={(200, "image/png"): bytes, 404: RegistrationErrorSerializer},
        tags=["Perfil"],
        description="Descarga privada de la imagen de perfil del propio usuario autenticado.",
    )
    def get(self, request):
        from rest_framework.exceptions import NotFound

        user = request.user
        if not user.profile_image:
            raise NotFound("No tienes una imagen de perfil cargada.")
        try:
            with user.profile_image.open("rb") as stream:
                content = stream.read()
        except OSError:
            raise NotFound("La imagen de perfil no se encuentra disponible.") from None
        response = HttpResponse(content, content_type="image/png")
        response["Cache-Control"] = "private, no-store"
        return response
