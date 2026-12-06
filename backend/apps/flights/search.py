"""Read-only flight search shared by HTTP and advisory consumers; never writes history."""

from django.db.models import Q
from django.utils import timezone

from .models import EstadoVuelo, Vuelo
from .serializers import FlightSearchRequestSerializer


def search_flights(params):
    serializer = FlightSearchRequestSerializer(data=params)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    now = timezone.now()
    base_qs = Vuelo.objects.filter(
        estado=EstadoVuelo.PROGRAMADO,
        salida_utc__gt=now,
        ruta__activa=True,
        ruta__origen__activa=True,
        ruta__destino__activa=True,
    ).select_related("ruta__origen", "ruta__destino")

    pasajeros = data.get("pasajeros", 1)
    clase = data.get("clase", "")
    tipo_vuelo = data.get("tipo_vuelo", "")
    precio_min = data.get("precio_min")
    precio_max = data.get("precio_max")
    orden = data.get("orden", "salida_asc")

    def filtrar_qs(qs, orig_id, orig_str, dest_id, dest_str, f_salida):
        if orig_id:
            qs = qs.filter(ruta__origen_id=orig_id)
        elif orig_str:
            qs = qs.filter(ruta__origen__nombre__icontains=orig_str)

        if dest_id:
            qs = qs.filter(ruta__destino_id=dest_id)
        elif dest_str:
            qs = qs.filter(ruta__destino__nombre__icontains=dest_str)

        if f_salida:
            qs = qs.filter(fecha_salida=f_salida)

        if tipo_vuelo:
            qs = qs.filter(tipo_vuelo=tipo_vuelo)

        if clase == "PRIMERA_CLASE":
            qs = qs.filter(cupos_disponibles_primera__gte=pasajeros)

        elif clase == "ECONOMICA":
            qs = qs.filter(cupos_disponibles_economica__gte=pasajeros)

        else:
            qs = qs.filter(
                Q(cupos_disponibles_economica__gte=pasajeros)
                | Q(cupos_disponibles_primera__gte=pasajeros)
            )

        from apps.sales.services import resolver_precio_vigente

        applicable = []
        for flight in qs:
            candidates = []
            if clase:
                candidates = [clase]
            else:
                candidates = [
                    c
                    for c in ("ECONOMICA", "PRIMERA_CLASE")
                    if (
                        flight.cupos_disponibles_primera
                        if c == "PRIMERA_CLASE"
                        else flight.cupos_disponibles_economica
                    )
                    >= pasajeros
                ]

            eligible = []
            for candidate in candidates:
                capacity = (
                    flight.cupos_disponibles_primera
                    if candidate == "PRIMERA_CLASE"
                    else flight.cupos_disponibles_economica
                )
                if capacity < pasajeros:
                    continue
                fare = resolver_precio_vigente(flight, candidate, now)
                eligible.append((candidate, fare))

            if not eligible:
                continue
            candidate, fare = min(
                eligible,
                key=lambda item: (item[1], item[0]),
            )
            if precio_min is not None and fare < precio_min:
                continue
            if precio_max is not None and fare > precio_max:
                continue
            applicable.append((flight, candidate, fare))

        reverse_price = orden == "precio_desc"
        reverse_time = orden == "salida_desc"
        if orden in ("precio_asc", "precio_desc"):
            applicable.sort(key=lambda item: (item[0].salida_utc, item[0].pk))
            applicable.sort(
                key=lambda item: item[2],
                reverse=reverse_price,
            )
        else:
            applicable.sort(
                key=lambda item: (
                    item[0].salida_utc,
                    item[2],
                    item[0].pk,
                ),
                reverse=reverse_time,
            )
        return [item[0] for item in applicable]

    vuelos_ida = filtrar_qs(
        base_qs,
        orig_id=data.get("origen_id"),
        orig_str=data.get("origen"),
        dest_id=data.get("destino_id"),
        dest_str=data.get("destino"),
        f_salida=data.get("fecha_salida"),
    )

    vuelos_regreso = []
    tipo_trayecto = data.get("tipo_trayecto", "UNICO")
    if tipo_trayecto == "COMPLETO":
        vuelos_regreso = filtrar_qs(
            base_qs,
            orig_id=data.get("destino_id"),
            orig_str=data.get("destino"),
            dest_id=data.get("origen_id"),
            dest_str=data.get("origen"),
            f_salida=data.get("fecha_regreso"),
        )
        selected_outbound_id = data.get("selected_outbound_id")
        if selected_outbound_id:
            outbound = Vuelo.objects.filter(pk=selected_outbound_id).first()
            if outbound:
                vuelos_regreso = [
                    flight for flight in vuelos_regreso if flight.salida_utc > outbound.llegada_utc
                ]

    return data, now, vuelos_ida, vuelos_regreso


def compatible_pair(outbound, inbound):
    return any(
        b.ruta.origen_id == a.ruta.destino_id
        and b.ruta.destino_id == a.ruta.origen_id
        and b.salida_utc > a.llegada_utc
        for a in outbound
        for b in inbound
    )
