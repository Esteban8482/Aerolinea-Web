import base64
import json
from io import BytesIO
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import pytest
from django.core.mail import EmailMessage, EmailMultiAlternatives
from django.core.management import call_command
from django.core.management.base import CommandError

from config.email_backends.brevo import BrevoEmailBackend, BrevoError


@pytest.fixture(autouse=True)
def provider(settings):
    settings.BREVO_API_KEY = "synthetic-key"
    settings.BREVO_SENDER_EMAIL = "sender@example.invalid"
    settings.BREVO_SENDER_NAME = "Alas"
    settings.BREVO_REPLY_TO = "reply@example.invalid"
    settings.BREVO_TIMEOUT = 10


def accepted():
    response = MagicMock()
    response.status = 201
    response.read.return_value = b'{"messageId":"synthetic-id"}'
    response.__enter__.return_value = response
    return response


def test_mapping_and_independent_notifications():
    first = EmailMultiAlternatives(
        "Prueba",
        "Texto",
        to=["one@example.invalid"],
        cc=["copy@example.invalid"],
        bcc=["hidden@example.invalid"],
    )
    first.attach_alternative("<p>HTML</p>", "text/html")
    first.attach("test.pdf", b"%PDF-synthetic", "application/pdf")
    second = EmailMessage(
        "Other", "Private", to=["two@example.invalid"], reply_to=["custom@example.invalid"]
    )
    with patch("config.email_backends.brevo.urlopen", return_value=accepted()) as http:
        assert BrevoEmailBackend().send_messages([first, second]) == 2
    payloads = [json.loads(call.args[0].data) for call in http.call_args_list]
    assert payloads[0]["textContent"] == "Texto"
    assert payloads[0]["htmlContent"] == "<p>HTML</p>"
    assert payloads[0]["sender"]["name"] == "Alas"
    assert payloads[0]["replyTo"]["email"] == "reply@example.invalid"
    assert payloads[1]["replyTo"]["email"] == "custom@example.invalid"
    assert base64.b64decode(payloads[0]["attachment"][0]["content"]) == b"%PDF-synthetic"
    assert payloads[0]["bcc"] == [{"email": "hidden@example.invalid"}]
    assert "one@example.invalid" not in json.dumps(payloads[1])
    assert "two@example.invalid" not in json.dumps(payloads[0])


@pytest.mark.parametrize("status", [400, 401, 403, 429, 500, 503])
def test_http_errors_are_sanitized_and_not_retried(status, caplog):
    error = HTTPError(
        "https://provider.invalid", status, "private data", {"Retry-After": "120"}, BytesIO()
    )
    message = EmailMessage("Secret", "token=private", to=["private@example.invalid"])
    with patch("config.email_backends.brevo.urlopen", side_effect=error) as http:
        with pytest.raises(BrevoError) as caught:
            BrevoEmailBackend().send_messages([message])
    assert caught.value.transient == (status == 429 or status >= 500)
    assert caught.value.retry_after == "120"
    assert http.call_count == 1
    assert "private" not in str(caught.value) + caplog.text


@pytest.mark.parametrize("error", [TimeoutError(), URLError("secret"), ValueError("bad json")])
def test_transport_failure_and_fail_silently(error):
    message = EmailMessage("Test", "Body", to=["test@example.invalid"])
    with patch("config.email_backends.brevo.urlopen", side_effect=error):
        with pytest.raises(BrevoError):
            BrevoEmailBackend().send_messages([message])
        assert BrevoEmailBackend(fail_silently=True).send_messages([message]) == 0


@pytest.mark.parametrize("body", [b"not json", b"{}", b"[]", b'{"messageId":null}'])
def test_invalid_acceptance_response(body):
    response = accepted()
    response.read.return_value = body
    with patch("config.email_backends.brevo.urlopen", return_value=response):
        with pytest.raises(BrevoError):
            BrevoEmailBackend().send_messages(
                [EmailMessage("Test", "Body", to=["x@example.invalid"])]
            )


def test_explicit_smoke_command(settings, capsys):
    settings.EMAIL_BACKEND = "config.email_backends.brevo.BrevoEmailBackend"
    with patch("config.email_backends.brevo.urlopen", return_value=accepted()) as http:
        call_command("send_test_email", to="test@example.invalid", pdf=True)
    assert json.loads(http.call_args.args[0].data)["attachment"][0]["name"] == "alas-test.pdf"
    assert "accepted" in capsys.readouterr().out
    with patch("config.email_backends.brevo.urlopen", side_effect=TimeoutError()):
        with pytest.raises(CommandError):
            call_command("send_test_email", to="test@example.invalid")


@pytest.mark.django_db(transaction=True)
def test_outbox_preserves_pending_job_and_provider_retry_after(settings):
    from datetime import timedelta

    from django.utils import timezone

    from apps.users.mail import process_verification_emails
    from apps.users.models import EmailVerification, User

    settings.EMAIL_BACKEND = "config.email_backends.brevo.BrevoEmailBackend"
    settings.EMAIL_VERIFICATION_FRONTEND_URL = "https://web.example.com/verificar"
    user = User.objects.create(email="outbox@example.invalid", role="CLIENTE")
    now = timezone.now()
    job = EmailVerification.objects.create(
        user=user,
        recipient=user.email,
        created_at=now,
        expires_at=now + timedelta(hours=24),
        next_attempt_at=now,
    )
    error = HTTPError("https://provider.invalid", 429, "private", {"Retry-After": "300"}, BytesIO())
    with patch("config.email_backends.brevo.urlopen", side_effect=error) as http:
        assert process_verification_emails() == (0, 1)
        assert process_verification_emails() == (0, 0)
        assert http.call_count == 1
    job.refresh_from_db()
    assert job.sent_at is None and job.attempts == 1
    assert job.lease_id is None
    assert job.next_attempt_at >= now + timedelta(seconds=300)
    assert job.last_error == "mail_unavailable"
