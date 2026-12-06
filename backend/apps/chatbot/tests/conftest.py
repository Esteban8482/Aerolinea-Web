import pytest
from rest_framework.test import APIClient

from apps.flights.catalogo import cargar_catalogo
from apps.flights.models import Ciudad
from apps.reference.models import Country, Locality


@pytest.fixture
def catalogue(db):
    cargar_catalogo()
    for city in Ciudad.objects.all():
        country, _ = Country.objects.get_or_create(
            code=city.codigo_pais,
            defaults={
                "id": 900000 + sum(map(ord, city.codigo_pais)),
                "name": "Colombia" if city.codigo_pais == "CO" else city.codigo_pais,
                "search_text": city.codigo_pais,
            },
        )
        locality, _ = Locality.objects.get_or_create(
            country=country,
            name=city.nombre,
            defaults={"id": 900000 + city.pk, "search_text": city.nombre},
        )
        city.locality = locality
        city.save(update_fields=["locality"])
    return list(Ciudad.objects.select_related("locality__country"))


@pytest.fixture
def client(db):
    client = APIClient(enforce_csrf_checks=True)
    token = client.get("/api/v1/auth/csrf/").json()["csrf_token"]
    client.credentials(HTTP_X_CSRFTOKEN=token)
    return client
