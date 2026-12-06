from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.users.limits import request_origin
from apps.users.permissions import IsAdministrator
from apps.users.root_access import APIView

from .errors import FlightNotFound
from .models import Ciudad, EstadoVuelo, Ruta, Vuelo
from .serializers import (
    CancelarVueloSerializer,
    CiudadSerializer,
    CrearRutaSerializer,
    EditarVueloSerializer,
    FlightSearchRequestSerializer,
    FlightSearchResultSerializer,
    ProgramarVueloSerializer,
    RutaSerializer,
    RutaUpdateSerializer,
    VueloDetalleSerializer,
    VueloListSerializer,
)
from .services import actualizar_ruta, cancelar_vuelo, crear_ruta, editar_vuelo, programar_vuelo


class CitiesView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CiudadSerializer(many=True)})
    def get(self, request):
        todos = request.query_params.get("todos") == "1"
        queryset = Ciudad.objects.all().order_by("nombre")
        if not (todos and request.user.is_authenticated and request.user.role == "ADMINISTRADOR"):
            queryset = queryset.filter(activa=True)
        return Response(CiudadSerializer(queryset, many=True).data)


class RoutesView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAdministrator()]
        return [AllowAny()]

    @extend_schema(responses={200: RutaSerializer(many=True)})
    def get(self, request):
        todos = request.query_params.get("todos") == "1"
        queryset = (
            Ruta.objects.all()
            .select_related("origen", "destino")
            .order_by("origen__nombre", "destino__nombre")
        )
        if not (todos and request.user.is_authenticated and request.user.role == "ADMINISTRADOR"):
            queryset = queryset.filter(activa=True)
        return Response(RutaSerializer(queryset, many=True).data)

    @extend_schema(request=CrearRutaSerializer, responses={201: RutaSerializer})
    def post(self, request):
        serializer = CrearRutaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        origen_id = serializer.validated_data["origen_id"]
        destino_id = serializer.validated_data["destino_id"]
        tipo_vuelo = serializer.validated_data["tipo_vuelo"]
        duracion_min = serializer.validated_data["duracion_min"]
        activa = serializer.validated_data.get("activa", True)

        ruta = crear_ruta(
            origen_id=origen_id,
            destino_id=destino_id,
            tipo_vuelo=tipo_vuelo,
            duracion_min=duracion_min,
            actor=request.user,
            activa=activa,
        )
        return Response(RutaSerializer(ruta).data, status=status.HTTP_201_CREATED)


class RouteDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdministrator]

    @extend_schema(request=RutaUpdateSerializer, responses={200: RutaSerializer})
    def patch(self, request, pk):
        serializer = RutaUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ruta = actualizar_ruta(actor=request.user, ruta_id=pk, data=serializer.validated_data)
        return Response(RutaSerializer(ruta).data)


class FlightsView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAdministrator()]
        return [AllowAny()]

    @extend_schema(responses={200: VueloListSerializer(many=True)})
    def get(self, request):
        queryset = Vuelo.objects.select_related("ruta__origen", "ruta__destino").order_by(
            "-salida_utc"
        )
        if not (request.user.is_authenticated and request.user.role == "ADMINISTRADOR"):
            queryset = queryset.filter(
                estado=EstadoVuelo.PROGRAMADO,
                salida_utc__gt=timezone.now(),
                ruta__activa=True,
                ruta__origen__activa=True,
                ruta__destino__activa=True,
            ).filter(Q(cupos_disponibles_economica__gt=0) | Q(cupos_disponibles_primera__gt=0))
        estado = request.query_params.get("estado")
        if estado:
            queryset = queryset.filter(estado=estado.upper())
        tipo_vuelo = request.query_params.get("tipo_vuelo")
        if tipo_vuelo:
            queryset = queryset.filter(tipo_vuelo=tipo_vuelo.upper())
        origen = request.query_params.get("origen")
        if origen:
            queryset = queryset.filter(ruta__origen__nombre__icontains=origen)
        destino = request.query_params.get("destino")
        if destino:
            queryset = queryset.filter(ruta__destino__nombre__icontains=destino)
        return Response(VueloListSerializer(queryset, many=True).data)

    @extend_schema(request=ProgramarVueloSerializer, responses={201: VueloDetalleSerializer})
    def post(self, request):
        serializer = ProgramarVueloSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vuelo = programar_vuelo(
            origen_id=serializer.validated_data["origen_id"],
            destino_id=serializer.validated_data["destino_id"],
            fecha_salida=serializer.validated_data["fecha_salida"],
            hora_salida=serializer.validated_data["hora_salida"],
            costo_persona_economica=serializer.validated_data["costo_persona_economica"],
            costo_persona_primera=serializer.validated_data.get("costo_persona_primera"),
            actor=request.user,
            ip_origen=request_origin(request),
            imagen_url=serializer.validated_data.get("imagen_url", ""),
        )
        return Response(VueloDetalleSerializer(vuelo).data, status=status.HTTP_201_CREATED)


class FlightDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsAdministrator()]
        return [AllowAny()]

    @extend_schema(responses={200: VueloDetalleSerializer})
    def get(self, request, pk):
        try:
            vuelo = (
                Vuelo.objects.select_related("ruta__origen", "ruta__destino", "creado_por")
                .prefetch_related("sillas", "noticias")
                .get(pk=pk)
            )
        except Vuelo.DoesNotExist:
            raise FlightNotFound() from None
        return Response(VueloDetalleSerializer(vuelo).data)

    @extend_schema(request=EditarVueloSerializer, responses={200: VueloDetalleSerializer})
    def patch(self, request, pk):
        serializer = EditarVueloSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vuelo = editar_vuelo(
            vuelo_id=pk,
            motivo=serializer.validated_data["motivo"],
            fecha_salida=serializer.validated_data.get("fecha_salida"),
            hora_salida=serializer.validated_data.get("hora_salida"),
            costo_persona_economica=serializer.validated_data.get("costo_persona_economica"),
            costo_persona_primera=serializer.validated_data.get("costo_persona_primera"),
            actor=request.user,
            ip_origen=request_origin(request),
        )
        return Response(VueloDetalleSerializer(vuelo).data, status=status.HTTP_200_OK)


class FlightCancelView(APIView):
    permission_classes = [IsAuthenticated, IsAdministrator]

    @extend_schema(request=CancelarVueloSerializer, responses={200: VueloDetalleSerializer})
    def post(self, request, pk):
        serializer = CancelarVueloSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vuelo = cancelar_vuelo(
            vuelo_id=pk,
            motivo=serializer.validated_data["motivo"],
            alternativa=serializer.validated_data.get("alternativa", "REINTEGRO"),
            actor=request.user,
            ip_origen=request_origin(request),
        )
        return Response(VueloDetalleSerializer(vuelo).data, status=status.HTTP_200_OK)


class FlightSearchView(APIView):
    permission_classes = [AllowAny]

    def _execute_search(self, request, params):
        from .search import search_flights

        data, now, vuelos_ida, vuelos_regreso = search_flights(params)
        pasajeros = data.get("pasajeros", 1)
        clase = data.get("clase", "")
        tipo_trayecto = data.get("tipo_trayecto", "UNICO")

        # Historial de búsqueda si autenticado como CLIENTE (RF-BSQ-09 / RF-REC-01)
        if (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "CLIENTE"
            and not data.get("selected_outbound_id")
        ):
            try:
                from apps.sales.models import HistorialBusqueda

                orig_obj = (
                    Ciudad.objects.filter(pk=data["origen_id"]).first()
                    if data.get("origen_id")
                    else None
                )
                dest_obj = (
                    Ciudad.objects.filter(pk=data["destino_id"]).first()
                    if data.get("destino_id")
                    else None
                )
                HistorialBusqueda.objects.create(
                    usuario=request.user,
                    origen_ciudad=orig_obj,
                    destino_ciudad=dest_obj,
                    origen=orig_obj.nombre
                    if orig_obj
                    else str(data.get("origen") or data.get("origen_id") or ""),
                    destino=dest_obj.nombre
                    if dest_obj
                    else str(data.get("destino") or data.get("destino_id") or ""),
                    tipo_trayecto=tipo_trayecto,
                    fecha_salida=data.get("fecha_salida"),
                    fecha_regreso=data.get("fecha_regreso"),
                    pasajeros=pasajeros,
                    clase=clase,
                )
            except Exception:
                pass

        return Response(
            {
                "tipo_trayecto": tipo_trayecto,
                "pasajeros": pasajeros,
                "clase": clase,
                "vuelos_ida": VueloListSerializer(
                    vuelos_ida,
                    many=True,
                    context={"clase": clase, "pasajeros": pasajeros, "now": now},
                ).data,
                "vuelos_regreso": (
                    VueloListSerializer(
                        vuelos_regreso,
                        many=True,
                        context={"clase": clase, "pasajeros": pasajeros, "now": now},
                    ).data
                    if tipo_trayecto == "COMPLETO"
                    else []
                ),
            }
        )

    @extend_schema(
        request=FlightSearchRequestSerializer,
        responses={200: FlightSearchResultSerializer},
    )
    def post(self, request):
        return self._execute_search(request, request.data)

    @extend_schema(responses={200: FlightSearchResultSerializer})
    def get(self, request):
        return self._execute_search(request, request.query_params)


class CatalogueCitiesView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: CiudadSerializer(many=True)})
    def get(self, request):
        origins = Vuelo.objects.filter(
            estado=EstadoVuelo.PROGRAMADO, salida_utc__gt=timezone.now()
        ).values("ruta__origen_id")
        cities = Ciudad.objects.filter(activa=True, pk__in=origins).order_by("nombre")
        return Response(CiudadSerializer(cities, many=True).data)


class FlightCatalogueView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[OpenApiParameter("origen_id", int, required=True)],
        responses={200: VueloListSerializer(many=True)},
    )
    def get(self, request):
        try:
            origin = int(request.query_params.get("origen_id", ""))
            if origin < 1:
                raise ValueError
        except (ValueError, TypeError):
            raise ValidationError({"origen_id": "Indica una ciudad válida."}) from None
        flights = (
            Vuelo.objects.filter(
                ruta__origen_id=origin,
                estado=EstadoVuelo.PROGRAMADO,
                salida_utc__gt=timezone.now(),
                ruta__activa=True,
                ruta__origen__activa=True,
                ruta__destino__activa=True,
            )
            .filter(Q(cupos_disponibles_economica__gt=0) | Q(cupos_disponibles_primera__gt=0))
            .select_related("ruta__origen", "ruta__destino")
            .order_by("salida_utc", "pk")
        )
        return Response(VueloListSerializer(flights, many=True).data)
