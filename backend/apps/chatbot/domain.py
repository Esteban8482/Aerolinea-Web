"""Read-only commercial adapters. Never fetch customer or financial records."""

from django.db.models import Q

from apps.flights.models import Ciudad, Ruta
from apps.flights.options import available_city_options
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
    """Use the existing bookable-city selector, including class capacity and date filters."""
    legs = [(criteria["origen_id"], criteria["destino_id"], criteria["fecha_salida"])]
    if criteria["tipo_trayecto"] == "COMPLETO":
        legs.append((criteria["destino_id"], criteria["origen_id"], criteria["fecha_regreso"]))
    for origin, destination, day in legs:
        params = {
            "side": "destination",
            "origin_id": origin,
            "selected_id": destination,
            "date": day,
            "passengers": criteria["pasajeros"],
        }
        if criteria["clase"]:
            params["travel_class"] = criteria["clase"]
        if not available_city_options(params):
            return False
    return True
