import pytest
from rest_framework.test import APIClient

from apps.users.models import User


@pytest.mark.django_db
@pytest.mark.parametrize("path", ["message", "reset"])
def test_csrf(path):
    response = APIClient(enforce_csrf_checks=True).post(
        f"/api/v1/chatbot/{path}/", {"message": "hola"}, format="json"
    )
    assert response.status_code == 403
    assert response.json()["code"] == "csrf_failed"


@pytest.mark.parametrize("role", ["ROOT", "ADMINISTRADOR"])
def test_role(client, role):
    user = (
        User.objects.create_root(root_id="chat-root", password="SyntheticPass2026!")
        if role == "ROOT"
        else User.objects.create_user(
            email=f"{role}@example.invalid", role=role, password="SyntheticPass2026!"
        )
    )
    client.force_authenticate(user)
    assert client.get("/api/v1/chatbot/options/").status_code == 403


def test_sensitive(client):
    secret = "mi contraseña es valorSecreto"
    res = client.post("/api/v1/chatbot/message/", {"message": secret}, format="json")
    assert res.status_code == 200
    assert "valorSecreto" not in str(res.json())
    assert "valorSecreto" not in str(dict(client.session))


def test_rate_limit(client):
    for _ in range(30):
        assert (
            client.post("/api/v1/chatbot/message/", {"message": "hola"}, format="json").status_code
            == 200
        )
    response = client.post("/api/v1/chatbot/message/", {"message": "hola"}, format="json")
    assert response.status_code == 429
    assert int(response["Retry-After"]) > 0


def test_sanitized_error(client, monkeypatch, caplog):
    def fail(*args):
        raise RuntimeError("DO-NOT-EXPOSE")

    monkeypatch.setattr("apps.chatbot.views.process", fail)
    res = client.post("/api/v1/chatbot/message/", {"message": "hola"}, format="json")
    assert res.status_code == 500
    assert res.json()["code"] == "internal_error"
    assert "DO-NOT-EXPOSE" not in res.content.decode() + caplog.text


def test_malformed_and_large(client):
    assert (
        client.post("/api/v1/chatbot/message/", "{", content_type="application/json").status_code
        == 400
    )
    assert (
        client.post("/api/v1/chatbot/message/", {"message": "x" * 5000}, format="json").status_code
        == 400
    )


def test_expiry_and_isolation(client):
    from apps.chatbot.constants import CHATBOT_SESSION_KEY
    from apps.chatbot.dialogue import new_state

    state = new_state("another-account")
    state["criteria"]["pasajeros"] = 5
    session = client.session
    session[CHATBOT_SESSION_KEY] = state
    session.save()
    assert client.get("/api/v1/chatbot/options/").json()["criteria"]["pasajeros"] is None
    state = new_state("anonymous")
    state["updated_at"] = 0
    state["criteria"]["pasajeros"] = 5
    session = client.session
    session[CHATBOT_SESSION_KEY] = state
    session.save()
    assert client.get("/api/v1/chatbot/options/").json()["criteria"]["pasajeros"] is None


def test_customer_reset_and_csrf(client):
    from django.contrib.sessions.models import Session
    from django.utils import timezone

    from apps.users.models import AccountSession

    user = User.objects.create_user(
        email="chat.customer@example.invalid",
        role="CLIENTE",
        username="chat-customer",
        first_name="Ana",
        last_name="Prueba",
        document_number="9800021",
        birth_date="1990-01-01",
        birth_place="Pereira",
        gender="F",
        password="SyntheticPass2026!",
        is_email_verified=True,
    )
    client.force_login(user)
    AccountSession.objects.create(
        session_id=client.session.session_key, user=user, last_activity_at=timezone.now()
    )
    token = client.get("/api/v1/auth/csrf/").json()["csrf_token"]
    client.credentials(HTTP_X_CSRFTOKEN=token)
    assert (
        client.post("/api/v1/chatbot/message/", {"message": "saldo"}, format="json").json()[
            "action"
        ]["destination"]
        == "wallet"
    )
    key = client.session.session_key
    activity = AccountSession.objects.get(session_id=key).last_activity_at
    assert client.post("/api/v1/chatbot/reset/", {}, format="json").status_code == 200
    assert Session.objects.filter(pk=key).exists()
    assert client.session["_auth_user_id"] == str(user.pk)
    assert AccountSession.objects.get(session_id=key).last_activity_at == activity
    client.credentials()
    assert (
        client.post("/api/v1/chatbot/message/", {"message": "hola"}, format="json").status_code
        == 403
    )


def test_unverified_guidance(client):
    user = User.objects.create_user(
        email="unverified.chat@example.invalid",
        role="CLIENTE",
        username="chat-customer",
        first_name="Ana",
        last_name="Prueba",
        document_number="9800021",
        birth_date="1990-01-01",
        birth_place="Pereira",
        gender="F",
        password="SyntheticPass2026!",
    )
    client.force_authenticate(user)
    result = client.post(
        "/api/v1/chatbot/message/", {"message": "retirar dinero"}, format="json"
    ).json()
    assert result["action"]["destination"] == "profile"
    assert "Verifica" in result["message"]


def test_reset_limit(client):
    for _ in range(10):
        assert client.post("/api/v1/chatbot/reset/", {}, format="json").status_code == 200
    assert client.post("/api/v1/chatbot/reset/", {}, format="json").status_code == 429


def test_origin_limit(client):
    from apps.users.limits import consume_limit

    for _ in range(120):
        consume_limit(
            scope="chatbot_message_origin", subject="127.0.0.1", maximum=120, window_seconds=60
        )
    assert (
        client.post("/api/v1/chatbot/message/", {"message": "hola"}, format="json").status_code
        == 429
    )
