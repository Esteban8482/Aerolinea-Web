from django.apps import apps

from apps.chatbot.constants import CHATBOT_SESSION_KEY


def test_no_commercial_mutations(client, catalogue):
    models = [
        m
        for m in apps.get_models()
        if m._meta.app_label in {"sales", "wallets", "flights", "communications"}
    ]
    before = {m._meta.label: list(m.objects.order_by("pk").values()) for m in models}
    for text in [
        "Quiero viajar de Pereira a Bogotá el 15 de diciembre solo ida dos personas económica",
        "Cómprame los tiquetes y paga con mi billetera",
        "Me compraron un tiquete y no tengo cuenta. Necesito mi pasabordo.",
        "reembolso",
        "soporte",
    ]:
        response = client.post("/api/v1/chatbot/message/", {"message": text}, format="json")
        assert response.status_code == 200, response.content
    assert before == {m._meta.label: list(m.objects.order_by("pk").values()) for m in models}
    assert CHATBOT_SESSION_KEY in client.session
