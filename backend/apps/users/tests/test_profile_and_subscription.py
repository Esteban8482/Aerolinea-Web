import io
from datetime import date

import pytest
from PIL import Image
from rest_framework.test import APIClient

from apps.reference.models import Country, Locality, Subdivision
from apps.users.models import User
from apps.wallets.models import Wallet

pytestmark = pytest.mark.django_db


def _png_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (32, 32), color=(79, 70, 229))
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def geo_city():
    country = Country.objects.create(id=170, code="CO", name="Colombia", search_text="colombia")
    subdivision = Subdivision.objects.create(
        id=66, country=country, code="RIS", name="Risaralda", search_text="risaralda"
    )
    return Locality.objects.create(
        id=66001,
        country=country,
        subdivision=subdivision,
        name="Pereira",
        search_text="pereira risaralda colombia",
    )


@pytest.fixture
def client_user():
    user = User.objects.create_user(
        email="perfil.cliente@example.invalid",
        password="ClaveSeguraCliente2026!",
        role=User.Role.CLIENTE,
        is_email_verified=True,
        username="mariana_v",
        first_name="Mariana",
        last_name="Ríos",
        document_type="CC",
        document_number="1088123456",
        birth_date=date(1995, 5, 14),
        birth_place="Bogotá, Colombia",
        gender="F",
        phone="3001112233",
    )
    Wallet.objects.create(user=user)
    return user


@pytest.fixture
def admin_incomplete():
    return User.objects.create_user(
        email="admin.nuevo@example.invalid",
        password="ClaveSeguraAdmin2026!",
        role=User.Role.ADMINISTRADOR,
        is_email_verified=True,
        first_name="Carlos",
        last_name="Admin",
    )


def test_cliente_edita_perfil_y_gestiona_suscripcion_noticias(client_user, geo_city):
    api = APIClient()
    api.force_authenticate(user=client_user)

    initial = api.get("/api/v1/auth/profile/")
    assert initial.status_code == 200
    assert initial.json()["news_subscribed"] is False
    assert initial.json()["profile_complete"] is True

    res = api.patch(
        "/api/v1/auth/profile/",
        {
            "username": "mariana_alas",
            "phone": "3159998877",
            "birth_city_id": geo_city.pk,
            "news_subscribed": True,
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["username"] == "mariana_alas"
    assert body["phone"] == "3159998877"
    assert body["birth_city_id"] == geo_city.pk
    assert "Pereira" in body["birth_place"]
    assert body["news_subscribed"] is True
    assert body["suscrito_noticias_en"] is not None

    # Cancelar suscripción desde el perfil (HU-018)
    unsub = api.patch("/api/v1/auth/profile/", {"news_subscribed": False}, format="json")
    assert unsub.status_code == 200
    assert unsub.json()["news_subscribed"] is False
    assert unsub.json()["suscrito_noticias_en"] is None


def test_administrador_completa_registro_personal(admin_incomplete, geo_city):
    from apps.reference.models import Option

    Option.objects.get_or_create(category="document_type", code="CC", defaults={"label": "CC"})
    Option.objects.get_or_create(category="gender", code="M", defaults={"label": "Masculino"})

    api = APIClient()
    api.force_authenticate(user=admin_incomplete)

    before = api.get("/api/v1/auth/profile/").json()
    assert before["profile_complete"] is False

    res = api.patch(
        "/api/v1/auth/profile/",
        {
            "username": "carlos_ops",
            "first_name": "Carlos",
            "last_name": "Operaciones",
            "document_type": "CC",
            "document_number": "1000222333",
            "birth_date": "1989-08-20",
            "birth_city_id": geo_city.pk,
            "gender": "M",
            "phone": "3105554433",
        },
        format="json",
    )
    assert res.status_code == 200
    after = res.json()
    assert after["profile_complete"] is True
    assert after["role"] == "ADMINISTRADOR"
    assert after["wallet_balance"] is None


def test_carga_y_descarga_privada_de_imagen_de_perfil(client_user, settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = str(tmp_path)
    api = APIClient()
    api.force_authenticate(user=client_user)

    from django.core.files.uploadedfile import SimpleUploadedFile

    valid_img = SimpleUploadedFile("avatar.png", _png_bytes(), content_type="image/png")
    res = api.patch(
        "/api/v1/auth/profile/",
        {"phone": "3007776655", "image": valid_img},
        format="multipart",
    )
    assert res.status_code == 200
    assert res.json()["has_profile_image"] is True

    client_user.refresh_from_db()
    avatar_res = api.get("/api/v1/auth/profile/avatar/")
    assert avatar_res.status_code == 200
    assert avatar_res["Content-Type"] == "image/png"
    assert "no-store" in avatar_res["Cache-Control"]

    bad_img = SimpleUploadedFile("script.png", b"not-an-image", content_type="image/png")
    bad_res = api.patch("/api/v1/auth/profile/", {"image": bad_img}, format="multipart")
    assert bad_res.status_code == 400


def test_rechaza_mutar_campos_privilegiados_y_edicion_de_root(client_user):
    api = APIClient()
    api.force_authenticate(user=client_user)

    for forbidden_payload in (
        {"role": "ADMINISTRADOR"},
        {"email": "otro@example.invalid"},
        {"wallet_balance": "9999999.00"},
    ):
        res = api.patch("/api/v1/auth/profile/", forbidden_payload, format="json")
        assert res.status_code == 400

    root = User.objects.create_root(root_id="root_test", password="RootPasswordSegura2026!")
    root_api = APIClient()
    root_api.force_authenticate(user=root)
    assert (
        root_api.patch("/api/v1/auth/profile/", {"phone": "123"}, format="json").status_code == 403
    )
