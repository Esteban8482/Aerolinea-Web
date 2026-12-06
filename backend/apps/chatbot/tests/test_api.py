import pytest

from apps.chatbot.constants import CHATBOT_SESSION_KEY


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": ""},
        {"message": " " * 3},
        {"message": "x" * 501},
        {"message": "hola", "selection_id": "x"},
        {"message": "hola", "url": "https://evil.invalid"},
        {"selection_id": "forged"},
        [],
    ],
)
def test_invalid(client, payload):
    assert client.post("/api/v1/chatbot/message/", payload, format="json").status_code == 400


def test_options_reset(client):
    session = client.session
    session["other"] = "keep"
    session.save()
    res = client.get("/api/v1/chatbot/options/")
    assert res.status_code == 200
    assert res["Cache-Control"] == "private, no-store"
    token = res.json()["suggestions"][0]["selection_id"]
    assert (
        client.post("/api/v1/chatbot/message/", {"selection_id": token}, format="json").status_code
        == 200
    )
    assert (
        client.post("/api/v1/chatbot/message/", {"selection_id": token}, format="json").status_code
        == 400
    )
    assert client.post("/api/v1/chatbot/reset/", {}, format="json").status_code == 200
    assert client.session["other"] == "keep"
    assert client.session[CHATBOT_SESSION_KEY]["criteria"]["origen_id"] is None
