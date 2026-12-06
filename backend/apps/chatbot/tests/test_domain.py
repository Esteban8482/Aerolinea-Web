from datetime import time, timedelta

from django.utils import timezone

from apps.chatbot.domain import has_availability, route_exists, validate_criteria
from apps.flights.models import Ciudad
from apps.flights.services import programar_vuelo
from apps.users.models import User


def test_real_availability(catalogue):
    admin = User.objects.create_user(
        email="admin.chat@example.invalid", role="ADMINISTRADOR", password="SyntheticPass2026!"
    )
    origin = Ciudad.objects.get(nombre="Pereira")
    dest = Ciudad.objects.get(nombre="Bogotá")
    day = timezone.localdate() + timedelta(days=5)
    c = dict(
        origen_id=origin.pk,
        destino_id=dest.pk,
        fecha_salida=day.isoformat(),
        fecha_regreso=None,
        tipo_trayecto="UNICO",
        pasajeros=2,
        clase="ECONOMICA",
    )
    assert route_exists(origin.pk, dest.pk)
    assert not has_availability(c)
    flight = programar_vuelo(
        origen_id=origin.pk,
        destino_id=dest.pk,
        fecha_salida=day,
        hora_salida=time(12),
        costo_persona_economica=100000,
        costo_persona_primera=200000,
        actor=admin,
    )
    assert validate_criteria(c)["pasajeros"] == 2
    assert has_availability(c)
    flight.cupos_disponibles_economica = 1
    flight.save()
    assert not has_availability(c)
    flight.estado = "CANCELADO"
    flight.save()
    assert not has_availability(c)


def test_inactive_coverage(catalogue):
    from apps.chatbot.domain import cities
    from apps.flights.models import Ruta

    origin = Ciudad.objects.get(nombre="Pereira")
    dest = Ciudad.objects.get(nombre="Bogotá")
    Ruta.objects.filter(origen=origin, destino=dest).update(activa=False)
    assert not route_exists(origin.pk, dest.pk)
    dest.activa = False
    dest.save()
    assert dest.pk not in {c.pk for c in cities()}
    assert not route_exists(origin.pk, dest.pk)
