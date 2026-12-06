"""Read-only commercial adapters. Never fetch customer or financial records."""

from django.db.models import Q

from apps.flights.models import Ciudad, Ruta
from apps.flights.serializers import FlightSearchRequestSerializer


def cities():
    return list(
        Ciudad.objects.filter(activa=True, locality__active=True, locality__country__active=True)
        .filter(Q(locality__subdivision__isnull=True) | Q(locality__subdivision__active=True))
        .select_related("locality__country", "locality__subdivision")
        .order_by("pk")[:200]
    )


def route_exists(origin, destination):
    return Ruta.objects.filter(
        origen_id=origin,
        destino_id=destination,
        activa=True,
        origen__activa=True,
        destino__activa=True,
    ).exists()


def validate_criteria(criteria):
    params = {k: v for k, v in criteria.items() if v is not None}
    serializer = FlightSearchRequestSerializer(data=params)
    serializer.is_valid(raise_exception=True)
    return params


def has_availability(criteria):
    from apps.flights.search import compatible_pair, search_flights

    _, _, outbound, inbound = search_flights(validate_criteria(criteria))
    if criteria["tipo_trayecto"] == "COMPLETO":
        return compatible_pair(outbound, inbound)
    return bool(outbound)
