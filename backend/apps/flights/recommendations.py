"""Motor determinista de recomendaciones de vuelos para clientes (HU-020 / RF-REC-01..08)."""

from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.sales.models import HistorialBusqueda, Tiquete
from apps.users.permissions import IsClient
from apps.users.root_access import APIView

from .models import Ciudad, EstadoVuelo, Promotion, Vuelo
from .serializers import VueloListSerializer


class FlightRecommendationSerializer(VueloListSerializer):
    motivo = serializers.CharField(read_only=True)
    fuente_recomendacion = serializers.ChoiceField(
        choices=["HISTORIAL", "RECIENTES"], read_only=True
    )

    class Meta(VueloListSerializer.Meta):
        fields = [*VueloListSerializer.Meta.fields, "motivo", "fuente_recomendacion"]


def _resolve_legacy_city_id(raw_value: str, cities_by_id: dict, cities_by_name: dict) -> int | None:
    cleaned = (raw_value or "").strip()
    if not cleaned:
        return None
    if cleaned.isdigit():
        cid = int(cleaned)
        return cid if cid in cities_by_id else None
    return cities_by_name.get(cleaned.lower())


def build_recommendations(user, limit: int = 12) -> list[Vuelo]:
    now = timezone.now()
    candidates = list(
        Vuelo.objects.filter(
            estado=EstadoVuelo.PROGRAMADO,
            salida_utc__gt=now,
            ruta__activa=True,
            ruta__origen__activa=True,
            ruta__destino__activa=True,
        )
        .filter(Q(cupos_disponibles_economica__gt=0) | Q(cupos_disponibles_primera__gt=0))
        .select_related("ruta__origen", "ruta__destino")
        .order_by("salida_utc", "pk")
    )
    if not candidates:
        return []

    promoted_flight_ids = set(
        Promotion.objects.filter(
            active=True,
            starts_at__lte=now,
            ends_at__gt=now,
            vuelo_id__in=[f.pk for f in candidates],
        ).values_list("vuelo_id", flat=True)
    )

    searches = list(
        HistorialBusqueda.objects.filter(usuario=user).order_by("-creado_en", "-pk")[:30]
    )
    purchased_tickets = list(
        Tiquete.objects.filter(compra__cliente=user)
        .select_related("vuelo__ruta")
        .order_by("-creado_en", "-pk")[:30]
    )

    has_history = bool(searches or purchased_tickets)
    if not has_history:
        recent_first = sorted(
            candidates,
            key=lambda f: (
                0 if f.pk in promoted_flight_ids else 1,
                -f.creado_en.timestamp(),
                f.salida_utc.timestamp(),
                f.pk,
            ),
        )[:limit]
        for flight in recent_first:
            flight.fuente_recomendacion = "RECIENTES"
            flight.motivo = (
                "Promoción vigente destacada"
                if flight.pk in promoted_flight_ids
                else "Vuelo programado recientemente"
            )
        return recent_first

    all_cities = list(Ciudad.objects.filter(activa=True).only("id", "nombre"))
    cities_by_id = {c.pk: c.nombre for c in all_cities}
    cities_by_name = {c.nombre.lower(): c.pk for c in all_cities}

    route_scores: dict[tuple[int, int], float] = {}
    dest_scores: dict[int, float] = {}
    orig_scores: dict[int, float] = {}
    route_sources: dict[tuple[int, int], str] = {}
    dest_sources: dict[int, str] = {}

    # Ponderación decreciente por antigüedad para reflejar inmediatamente la última búsqueda/compra
    for idx, s in enumerate(searches):
        weight = max(10.0, 45.0 - idx * 1.5)
        orig_id = s.origen_ciudad_id or _resolve_legacy_city_id(
            s.origen, cities_by_id, cities_by_name
        )
        dest_id = s.destino_ciudad_id or _resolve_legacy_city_id(
            s.destino, cities_by_id, cities_by_name
        )
        if orig_id and dest_id:
            pair = (orig_id, dest_id)
            route_scores[pair] = route_scores.get(pair, 0.0) + weight
            route_sources.setdefault(pair, "búsqueda")
        if dest_id:
            dest_scores[dest_id] = dest_scores.get(dest_id, 0.0) + weight * 0.7
            dest_sources.setdefault(dest_id, "búsqueda")
        if orig_id:
            orig_scores[orig_id] = orig_scores.get(orig_id, 0.0) + weight * 0.4

    for idx, t in enumerate(purchased_tickets):
        weight = max(12.0, 50.0 - idx * 1.5)
        orig_id = t.vuelo.ruta.origen_id
        dest_id = t.vuelo.ruta.destino_id
        pair = (orig_id, dest_id)
        return_pair = (dest_id, orig_id)
        route_scores[pair] = route_scores.get(pair, 0.0) + weight
        route_sources[pair] = "compra"
        route_scores[return_pair] = route_scores.get(return_pair, 0.0) + weight * 0.65
        route_sources.setdefault(return_pair, "regreso")
        dest_scores[dest_id] = dest_scores.get(dest_id, 0.0) + weight * 0.75
        dest_sources[dest_id] = "compra"
        orig_scores[orig_id] = orig_scores.get(orig_id, 0.0) + weight * 0.4

    scored: list[tuple[float, Vuelo, str, str]] = []
    for flight in candidates:
        pair = (flight.ruta.origen_id, flight.ruta.destino_id)
        promo_bonus = 8.0 if flight.pk in promoted_flight_ids else 0.0
        if pair in route_scores:
            src = route_sources.get(pair, "historial")
            if src == "compra":
                reason = (
                    f"Ruta frecuente en tus compras ({flight.ruta.origen.nombre} → "
                    f"{flight.ruta.destino.nombre})"
                )
            elif src == "regreso":
                reason = f"Trayecto de regreso sugerido desde {flight.ruta.origen.nombre}"
            else:
                reason = f"Basado en tus búsquedas hacia {flight.ruta.destino.nombre}"
            scored.append((100.0 + route_scores[pair] + promo_bonus, flight, reason, "HISTORIAL"))
        elif flight.ruta.destino_id in dest_scores:
            reason = f"Basado en tu interés en {flight.ruta.destino.nombre}"
            scored.append(
                (
                    50.0 + dest_scores[flight.ruta.destino_id] + promo_bonus,
                    flight,
                    reason,
                    "HISTORIAL",
                )
            )
        elif flight.ruta.origen_id in orig_scores:
            reason = f"Saliendo desde tu ciudad frecuente ({flight.ruta.origen.nombre})"
            scored.append(
                (
                    20.0 + orig_scores[flight.ruta.origen_id] + promo_bonus,
                    flight,
                    reason,
                    "HISTORIAL",
                )
            )
        else:
            reason = (
                "Promoción vigente destacada"
                if flight.pk in promoted_flight_ids
                else "Oferta disponible recomendada"
            )
            scored.append((promo_bonus, flight, reason, "RECIENTES"))

    scored.sort(
        key=lambda item: (
            -item[0],
            item[1].salida_utc.timestamp(),
            item[1].pk,
        )
    )
    selected = []
    for _, flight, reason, source in scored[:limit]:
        flight.motivo = reason
        flight.fuente_recomendacion = source
        selected.append(flight)
    return selected


class FlightRecommendationsView(APIView):
    permission_classes = [IsAuthenticated, IsClient]

    @extend_schema(
        responses={200: FlightRecommendationSerializer(many=True)},
        description=(
            "Genera recomendaciones de vuelos programados para usuarios autenticados con rol "
            "Cliente a partir de su historial de búsquedas y compras (HU-020)."
        ),
    )
    def get(self, request):
        now = timezone.now()
        flights = build_recommendations(request.user)
        return Response(
            FlightRecommendationSerializer(
                flights,
                many=True,
                context={"now": now, "pasajeros": 1},
            ).data
        )
