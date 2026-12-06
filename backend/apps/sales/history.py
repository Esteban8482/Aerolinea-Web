"""Consulta unificada y filtrada del historial del cliente (HU-015 / RF-COM-23 / RF-CHK-09)."""

from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.flights.models import EstadoVuelo, TipoVuelo
from apps.flights.serializers import SillaSerializer, VueloListSerializer
from apps.users.permissions import HasVerifiedEmail, IsClient
from apps.users.root_access import APIView

from .models import (
    Compra,
    EstadoCheckin,
    EstadoCompra,
    EstadoReserva,
    EstadoTiquete,
    Reserva,
    Tiquete,
)
from .serializers import ViajeroSerializer
from .services import liberar_reserva_si_vencida, resolver_precio_vigente


class HistoryQuerySerializer(serializers.Serializer):
    categoria = serializers.ChoiceField(
        choices=["TODAS", "COMPRAS", "RESERVAS", "CANCELACIONES"],
        required=False,
        default="TODAS",
    )
    estado = serializers.CharField(max_length=30, required=False, allow_blank=True, default="")
    fecha_desde = serializers.DateField(required=False)
    fecha_hasta = serializers.DateField(required=False)
    vuelo = serializers.CharField(max_length=80, required=False, allow_blank=True, default="")

    def validate(self, attrs):
        desde = attrs.get("fecha_desde")
        hasta = attrs.get("fecha_hasta")
        if desde and hasta and desde > hasta:
            raise serializers.ValidationError(
                {"fecha_desde": "La fecha inicial no puede ser posterior a la fecha final."}
            )
        return attrs


class HistoryTicketSerializer(serializers.ModelSerializer):
    purchase_id = serializers.IntegerField(source="compra_id", read_only=True)
    locator = serializers.CharField(source="compra.localizador", read_only=True)
    vuelo = VueloListSerializer(read_only=True)
    viajero = ViajeroSerializer(read_only=True)
    silla = SillaSerializer(read_only=True)
    can_checkin = serializers.BooleanField(read_only=True)
    can_change_seat = serializers.BooleanField(read_only=True)
    can_download_boarding_pass = serializers.BooleanField(read_only=True)

    class Meta:
        model = Tiquete
        fields = [
            "id",
            "codigo_tiquete",
            "purchase_id",
            "locator",
            "vuelo",
            "viajero",
            "silla",
            "clase",
            "precio_pagado",
            "numero_cambios_silla",
            "estado_checkin",
            "fecha_checkin",
            "estado",
            "can_checkin",
            "can_change_seat",
            "can_download_boarding_pass",
        ]


class HistoryOperationSerializer(serializers.Serializer):
    operation_type = serializers.ChoiceField(choices=["COMPRA", "RESERVA"])
    id = serializers.IntegerField()
    fecha_operacion = serializers.DateTimeField()
    estado = serializers.CharField()
    localizador = serializers.CharField(allow_blank=True)
    tipo_trayecto = serializers.CharField()
    clase = serializers.CharField()
    valor_total = serializers.DecimalField(max_digits=14, decimal_places=2)
    currency = serializers.CharField()
    limite_vigencia = serializers.DateTimeField(allow_null=True)
    fecha_cancelacion = serializers.DateTimeField(allow_null=True)
    disrupted = serializers.BooleanField()
    pending_resolutions = serializers.ListField(child=serializers.IntegerField())
    can_purchase = serializers.BooleanField()
    can_cancel = serializers.BooleanField()
    can_checkin = serializers.BooleanField()
    vuelos = VueloListSerializer(many=True)
    viajeros = ViajeroSerializer(many=True)
    tiquetes = HistoryTicketSerializer(many=True)


def _cancel_margin_hours(flight) -> int:
    return 1 if flight.tipo_vuelo == TipoVuelo.NACIONAL else 3


def _ticket_flags(ticket: Tiquete, compra_confirmada: bool, now):
    flight_scheduled = ticket.vuelo.estado == EstadoVuelo.PROGRAMADO
    active_ticket = compra_confirmada and ticket.estado == EstadoTiquete.ACTIVO
    in_checkin_window = (
        flight_scheduled
        and (ticket.vuelo.salida_utc - timedelta(hours=24)) <= now < ticket.vuelo.salida_utc
    )
    ticket.can_checkin = bool(
        active_ticket and ticket.estado_checkin == EstadoCheckin.PENDIENTE and in_checkin_window
    )
    ticket.can_change_seat = bool(
        active_ticket
        and flight_scheduled
        and ticket.estado_checkin != EstadoCheckin.CONFIRMADO
        and ticket.numero_cambios_silla == 0
        and now < ticket.vuelo.salida_utc
    )
    ticket.can_download_boarding_pass = bool(
        active_ticket and ticket.estado_checkin == EstadoCheckin.CONFIRMADO
    )
    return ticket


def serialize_purchase_history(compra: Compra, now=None) -> dict:
    now = now or timezone.now()
    tickets = list(compra.tiquetes.all())
    compra_confirmada = compra.estado == EstadoCompra.CONFIRMADA
    for t in tickets:
        _ticket_flags(t, compra_confirmada, now)

    unique_flights = {}
    unique_travelers = {}
    for t in tickets:
        unique_flights[t.vuelo_id] = t.vuelo
        unique_travelers[t.viajero_id] = t.viajero

    flights_sorted = sorted(unique_flights.values(), key=lambda f: (f.salida_utc, f.pk))
    active_tickets = [t for t in tickets if t.estado == EstadoTiquete.ACTIVO]
    has_pending_resolutions = any(t.estado == EstadoTiquete.PENDIENTE_RESOLUCION for t in tickets)
    pending_ids = list(compra.cancellations.filter(status="PENDING").values_list("pk", flat=True))

    can_cancel = bool(
        compra_confirmada
        and not has_pending_resolutions
        and active_tickets
        and all(
            t.vuelo.estado == EstadoVuelo.PROGRAMADO
            and now < (t.vuelo.salida_utc - timedelta(hours=_cancel_margin_hours(t.vuelo)))
            for t in active_tickets
        )
    )
    can_checkin = any(t.can_checkin for t in tickets)
    clase = tickets[0].clase if tickets else ""
    any_flight_cancelled = any(f.estado == EstadoVuelo.CANCELADO for f in flights_sorted)

    return {
        "operation_type": "COMPRA",
        "id": compra.pk,
        "fecha_operacion": compra.fecha_compra,
        "estado": compra.estado,
        "localizador": compra.localizador,
        "tipo_trayecto": compra.tipo_trayecto,
        "clase": clase,
        "valor_total": str(compra.valor_pagado),
        "currency": "COP",
        "limite_vigencia": None,
        "fecha_cancelacion": compra.fecha_cancelacion,
        "disrupted": bool(compra.disrupted or any_flight_cancelled or has_pending_resolutions),
        "pending_resolutions": pending_ids,
        "can_purchase": False,
        "can_cancel": can_cancel,
        "can_checkin": can_checkin,
        "vuelos": VueloListSerializer(flights_sorted, many=True, context={"now": now}).data,
        "viajeros": ViajeroSerializer(list(unique_travelers.values()), many=True).data,
        "tiquetes": HistoryTicketSerializer(tickets, many=True, context={"now": now}).data,
    }


def serialize_reservation_history(reserva: Reserva, now=None) -> dict:
    now = now or timezone.now()
    liberar_reserva_si_vencida(reserva)
    reserva.refresh_from_db()

    flights = [reserva.vuelo] + ([reserva.vuelo_regreso] if reserva.vuelo_regreso_id else [])
    travelers = [rv.viajero for rv in reserva.viajeros_reserva.all()]
    pax_count = max(1, len(travelers))
    estimated = sum(
        (resolver_precio_vigente(f, reserva.clase, now) for f in flights),
        Decimal("0.00"),
    ) * Decimal(pax_count)

    vigente = (
        reserva.estado == EstadoReserva.VIGENTE
        and now < reserva.limite_vigencia
        and all(f.estado == EstadoVuelo.PROGRAMADO and f.salida_utc > now for f in flights)
    )
    any_flight_cancelled = any(f.estado == EstadoVuelo.CANCELADO for f in flights)

    return {
        "operation_type": "RESERVA",
        "id": reserva.pk,
        "fecha_operacion": reserva.creada_en,
        "estado": reserva.estado,
        "localizador": "",
        "tipo_trayecto": reserva.tipo_trayecto,
        "clase": reserva.clase,
        "valor_total": f"{estimated:.2f}",
        "currency": "COP",
        "limite_vigencia": reserva.limite_vigencia,
        "fecha_cancelacion": None,
        "disrupted": any_flight_cancelled,
        "pending_resolutions": [],
        "can_purchase": vigente,
        "can_cancel": reserva.estado == EstadoReserva.VIGENTE and now < reserva.limite_vigencia,
        "can_checkin": False,
        "vuelos": VueloListSerializer(flights, many=True, context={"now": now}).data,
        "viajeros": ViajeroSerializer(travelers, many=True).data,
        "tiquetes": [],
    }


def _matches_flight_query(item: dict, query_text: str) -> bool:
    if not query_text:
        return True
    needle = query_text.strip().lower()
    if not needle:
        return True
    if item["localizador"] and needle in item["localizador"].lower():
        return True
    for f in item["vuelos"]:
        haystack = (
            f"{f.get('codigo_vuelo', '')} {f.get('origen', '')} {f.get('destino', '')}".lower()
        )
        if needle in haystack:
            return True
    return False


def build_client_history(user, params: dict) -> list[dict]:
    now = timezone.now()
    categoria = params.get("categoria", "TODAS")
    estado = (params.get("estado") or "").strip().upper()
    fecha_desde = params.get("fecha_desde")
    fecha_hasta = params.get("fecha_hasta")
    vuelo_q = params.get("vuelo", "")

    items: list[dict] = []

    if categoria in ("TODAS", "COMPRAS", "CANCELACIONES"):
        compras = (
            Compra.objects.filter(cliente=user)
            .prefetch_related(
                "tiquetes__vuelo__ruta__origen",
                "tiquetes__vuelo__ruta__destino",
                "tiquetes__viajero",
                "tiquetes__silla",
                "cancellations",
            )
            .order_by("-fecha_compra", "-pk")
        )
        for compra in compras:
            data = serialize_purchase_history(compra, now=now)
            if categoria == "CANCELACIONES" and not (
                compra.estado == EstadoCompra.CANCELADA or data["disrupted"]
            ):
                continue
            items.append(data)

    if categoria in ("TODAS", "RESERVAS", "CANCELACIONES"):
        reservas = (
            Reserva.objects.filter(cliente=user)
            .select_related(
                "vuelo__ruta__origen",
                "vuelo__ruta__destino",
                "vuelo_regreso__ruta__origen",
                "vuelo_regreso__ruta__destino",
            )
            .prefetch_related("viajeros_reserva__viajero")
            .order_by("-creada_en", "-pk")
        )
        for reserva in reservas:
            data = serialize_reservation_history(reserva, now=now)
            if categoria == "CANCELACIONES" and not (
                data["estado"] in (EstadoReserva.CANCELADA, EstadoReserva.VENCIDA)
                or data["disrupted"]
            ):
                continue
            items.append(data)

    filtered = []
    for item in items:
        if estado and item["estado"].upper() != estado:
            continue
        op_date = timezone.localtime(item["fecha_operacion"]).date()
        if fecha_desde and op_date < fecha_desde:
            continue
        if fecha_hasta and op_date > fecha_hasta:
            continue
        if not _matches_flight_query(item, vuelo_q):
            continue
        filtered.append(item)

    filtered.sort(key=lambda entry: (entry["fecha_operacion"], entry["id"]), reverse=True)
    return filtered


class ClientHistoryListView(APIView):
    permission_classes = [IsAuthenticated, IsClient, HasVerifiedEmail]

    @extend_schema(
        parameters=[HistoryQuerySerializer],
        responses={200: HistoryOperationSerializer(many=True)},
        description=(
            "Consulta unificada y filtrable de reservas, compras y cancelaciones "
            "del cliente autenticado (HU-015)."
        ),
    )
    def get(self, request):
        query = HistoryQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        return Response(build_client_history(request.user, query.validated_data))


class ClientHistoryDetailView(APIView):
    permission_classes = [IsAuthenticated, IsClient, HasVerifiedEmail]

    @extend_schema(
        responses={200: HistoryOperationSerializer},
        description=(
            "Detalle de una operación propia (compra o reserva), verificando propiedad "
            "del recurso (HU-015 / RNF-SEG-12)."
        ),
    )
    def get(self, request, kind: str, pk: int):
        normalized = kind.strip().lower()
        now = timezone.now()
        if normalized == "compra":
            compra = (
                Compra.objects.prefetch_related(
                    "tiquetes__vuelo__ruta__origen",
                    "tiquetes__vuelo__ruta__destino",
                    "tiquetes__viajero",
                    "tiquetes__silla",
                    "cancellations",
                )
                .filter(pk=pk, cliente=request.user)
                .first()
            )
            if compra is None:
                raise NotFound("La compra solicitada no existe o no pertenece a tu cuenta.")
            return Response(serialize_purchase_history(compra, now=now))
        if normalized == "reserva":
            reserva = (
                Reserva.objects.select_related(
                    "vuelo__ruta__origen",
                    "vuelo__ruta__destino",
                    "vuelo_regreso__ruta__origen",
                    "vuelo_regreso__ruta__destino",
                )
                .prefetch_related("viajeros_reserva__viajero")
                .filter(pk=pk, cliente=request.user)
                .first()
            )
            if reserva is None:
                raise NotFound("La reserva solicitada no existe o no pertenece a tu cuenta.")
            return Response(serialize_reservation_history(reserva, now=now))
        raise serializers.ValidationError(
            {"kind": "El tipo de operación debe ser 'compra' o 'reserva'."}
        )
