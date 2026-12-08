from decimal import Decimal

import pytest

from apps.flights.seat_codes import seat_code
from apps.flights.serializers import SillaSerializer
from apps.sales.history import HistoryTicketSerializer
from apps.sales.serializers import TiqueteSerializer
from apps.sales.services import comprar_tiquetes
from apps.wallets.services import depositar


@pytest.mark.parametrize(
    "kind,total,boundary,last",
    [
        ("NACIONAL", 150, 25, "28E"),
        ("INTERNACIONAL", 250, 50, "32B"),
    ],
)
def test_entire_cabin_unique_and_complete(kind, total, boundary, last):
    codes = [
        seat_code(kind, n, "PRIMERA_CLASE" if n <= boundary else "ECONOMICA")
        for n in range(1, total + 1)
    ]
    assert len(set(codes)) == total
    assert len(codes[:boundary]) == boundary
    assert len(codes[boundary:]) == total - boundary
    assert codes[-1] == last
    first_end = 7 if kind == "NACIONAL" else 9
    economy_start = 8 if kind == "NACIONAL" else 10
    assert all(int(code[:-1]) <= first_end for code in codes[:boundary])
    assert all(int(code[:-1]) >= economy_start for code in codes[boundary:])


@pytest.mark.parametrize(
    "kind,examples",
    [
        (
            "NACIONAL",
            {
                1: "1A",
                2: "1C",
                3: "1D",
                4: "1F",
                5: "2A",
                24: "6F",
                25: "7A",
                26: "8A",
                27: "8B",
                31: "8F",
                32: "9A",
                150: "28E",
            },
        ),
        (
            "INTERNACIONAL",
            {
                1: "1A",
                2: "1C",
                6: "1K",
                7: "2A",
                48: "8K",
                49: "9A",
                50: "9C",
                51: "10A",
                52: "10B",
                59: "10K",
                60: "11A",
                250: "32B",
            },
        ),
    ],
)
def test_all_specified_examples(kind, examples):
    boundary = 25 if kind == "NACIONAL" else 50
    for number, expected in examples.items():
        assert (
            seat_code(kind, number, "PRIMERA_CLASE" if number <= boundary else "ECONOMICA")
            == expected
        )


@pytest.mark.parametrize(
    "kind,number,cabin",
    [
        ("UNKNOWN", 1, "PRIMERA_CLASE"),
        ("NACIONAL", 0, "PRIMERA_CLASE"),
        ("NACIONAL", 151, "ECONOMICA"),
        ("INTERNACIONAL", 251, "ECONOMICA"),
        ("NACIONAL", 26, "PRIMERA_CLASE"),
        ("INTERNACIONAL", 50, "ECONOMICA"),
    ],
)
def test_inconsistent_records_are_not_guessed(kind, number, cabin):
    with pytest.raises(ValueError):
        seat_code(kind, number, cabin)


@pytest.mark.django_db
@pytest.mark.parametrize("fixture,total", [("vuelo_nacional", 150), ("vuelo_internacional", 250)])
def test_serialized_inventory_identity_is_readonly_and_state_independent(request, fixture, total):
    flight = request.getfixturevalue(fixture)
    seats = list(flight.sillas.select_related("vuelo").order_by("-numero_silla"))
    original = {seat.pk: (seat.numero_silla, seat.clase) for seat in seats}
    identities = None
    for state in ["DISPONIBLE", "RESERVADA", "OCUPADA"]:
        for seat in seats:
            seat.estado = state
        data = SillaSerializer(seats, many=True).data
        current = {item["id"]: item["codigo_silla"] for item in data}
        assert len(current) == total
        assert len(set(current.values())) == total
        if identities is not None:
            assert current == identities
        identities = current
        for item in data:
            assert (item["numero_silla"], item["clase"]) == original[item["id"]]
            assert set(item) == {
                "id",
                "numero_silla",
                "clase",
                "estado",
                "espacio_extra",
                "codigo_silla",
            }
    assert SillaSerializer().fields["codigo_silla"].read_only
    assert list(
        flight.sillas.values_list("numero_silla", flat=True).order_by("numero_silla")
    ) == list(range(1, total + 1))


@pytest.mark.django_db
@pytest.mark.parametrize("fixture", ["vuelo_nacional", "vuelo_internacional"])
def test_ticket_and_history_share_authoritative_seat_code(request, fixture, cliente_con_billetera):
    flight = request.getfixturevalue(fixture)
    depositar(cliente_con_billetera.wallet.pk, Decimal("5000000"), "Saldo para prueba aislada")
    purchase = comprar_tiquetes(
        cliente=cliente_con_billetera,
        vuelo_id=flight.pk,
        clase="ECONOMICA",
        accepted_total=flight.costo_persona_economica,
        viajeros_data=[
            dict(
                documento="CABIN01",
                tipo_documento="CC",
                nombres="Ana",
                apellidos="Muñoz",
                fecha_nacimiento="1990-01-01",
                genero="F",
                telefono="3001234567",
                correo="cabin@example.invalid",
                nombre_contacto="Contacto",
                telefono_contacto="3007654321",
            )
        ],
    )
    ticket = purchase.tiquetes.select_related("silla__vuelo", "vuelo", "viajero", "compra").get()
    expected = seat_code(flight.tipo_vuelo, ticket.silla.numero_silla, ticket.clase)
    assert TiqueteSerializer(ticket).data["silla"]["codigo_silla"] == expected
    assert HistoryTicketSerializer(ticket).data["silla"]["codigo_silla"] == expected


@pytest.mark.django_db
@pytest.mark.parametrize(
    "scenario",
    [
        "OCUPADA",
        "RESERVADA",
        "OTHER_FLIGHT",
        "OTHER_OWNER",
        "GUEST_OTHER",
        "ROOT",
        "CANCELADO",
        "REALIZADO",
    ],
)
def test_seat_map_preserves_existing_restrictions(
    scenario, cliente_client, cliente_con_billetera, vuelo_nacional, vuelo_internacional, settings
):
    from apps.sales.checkin import request_link
    from apps.sales.models import JourneyNotification
    from apps.users.models import User

    travellers = [
        dict(
            documento=f"CAB-BOUND-{i}",
            tipo_documento="CC",
            nombres="Ana",
            apellidos="Muñoz",
            fecha_nacimiento="1990-01-01",
            genero="F",
            telefono="3001234567",
            correo=f"cabin{i}@example.invalid",
            nombre_contacto="Contacto",
            telefono_contacto="3007654321",
        )
        for i in range(2)
    ]
    purchase = comprar_tiquetes(
        cliente=cliente_con_billetera,
        vuelo_id=vuelo_nacional.pk,
        clase="ECONOMICA",
        accepted_total=vuelo_nacional.costo_persona_economica * 2,
        viajeros_data=travellers,
    )
    tickets = list(purchase.tiquetes.order_by("pk"))
    target = tickets[0]
    candidate = vuelo_nacional.sillas.filter(clase="ECONOMICA", estado="DISPONIBLE").first()
    original = target.silla_id
    endpoint = f"/api/v1/sales/tickets/{target.pk}/change-seat/"
    body = {"nueva_silla_id": candidate.pk}
    headers = {}
    expected = 400
    if scenario in ("OCUPADA", "RESERVADA"):
        candidate.estado = scenario
        candidate.save(update_fields=["estado"])
    elif scenario == "OTHER_FLIGHT":
        body["nueva_silla_id"] = vuelo_internacional.sillas.filter(clase="ECONOMICA").first().pk
    elif scenario == "OTHER_OWNER":
        other = User.objects.create_user(
            email="other.cabin@example.invalid",
            role="CLIENTE",
            username="cabin_other",
            first_name="Otro",
            last_name="Cliente",
            document_number="CAB999",
            birth_date="1990-01-01",
            birth_place="Bogotá",
            gender="M",
        )
        cliente_client.force_authenticate(other)
        expected = 404
    elif scenario in ("GUEST_OTHER", "ROOT"):
        settings.GUEST_CHECKIN_FRONTEND_URL = "https://example.invalid/check-in"
        request_link(
            purchase.localizador, "CC", travellers[0]["documento"], travellers[0]["correo"]
        )
        token = (
            JourneyNotification.objects.get(subject="Acceso seguro al check-in")
            .body.split("#token=")[1]
            .split(".")[0]
        )
        headers["HTTP_X_CHECKIN_TOKEN"] = token
        target = tickets[1]
        original = target.silla_id
        endpoint = f"/api/v1/sales/check-in/tickets/{target.pk}/seat/"
        body = {"seat_id": candidate.pk}
        expected = 404
        if scenario == "ROOT":
            actor = User.objects.create_root(
                root_id="cabin-root", password="CabinRoot-only-tests-2026"
            )
            cliente_client.force_authenticate(actor)
            expected = 403
        headers["HTTP_X_CSRFTOKEN"] = cliente_client.get("/api/v1/auth/csrf/").data["csrf_token"]
    else:
        vuelo_nacional.estado = scenario
        vuelo_nacional.save(update_fields=["estado"])
    response = cliente_client.post(endpoint, body, format="json", **headers)
    assert response.status_code == expected, response.data
    target.refresh_from_db()
    assert target.silla_id == original and target.numero_cambios_silla == 0
