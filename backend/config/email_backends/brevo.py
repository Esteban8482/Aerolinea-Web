"""Django transport for Brevo; a successful call means provider acceptance only."""

import base64
import json
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class BrevoError(Exception):
    def __init__(self, *, transient=False, retry_after=None):
        super().__init__("Transactional email provider unavailable")
        self.transient = transient
        self.retry_after = retry_after


def address(value):
    name, email = parseaddr(value)
    return {"email": email, **({"name": name} if name else {})}


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        accepted = 0
        for message in email_messages or []:
            if not message.recipients():
                continue
            try:
                payload = {
                    "sender": {
                        "email": settings.BREVO_SENDER_EMAIL,
                        "name": settings.BREVO_SENDER_NAME,
                    },
                    "subject": message.subject,
                    "textContent": message.body if message.content_subtype != "html" else "",
                }
                if message.content_subtype == "html":
                    payload["htmlContent"] = message.body
                for alternative in getattr(message, "alternatives", []):
                    if alternative[1] == "text/html":
                        payload["htmlContent"] = alternative[0]
                for key in ("to", "cc", "bcc"):
                    values = getattr(message, key)
                    if values:
                        payload[key] = [address(value) for value in values]
                replies = message.reply_to or [settings.BREVO_REPLY_TO]
                if len(replies) != 1:
                    raise BrevoError()
                payload["replyTo"] = address(replies[0])
                attachments = []
                for attachment in message.attachments:
                    if hasattr(attachment, "as_bytes"):
                        content = attachment.as_bytes()
                        name = attachment.get_filename() or "attachment.eml"
                    else:
                        name, content, _ = attachment
                        if isinstance(content, str):
                            content = content.encode()
                    attachments.append(
                        {"name": name, "content": base64.b64encode(content).decode("ascii")}
                    )
                if attachments:
                    payload["attachment"] = attachments
                request = Request(
                    "https://api.brevo.com/v3/smtp/email",
                    data=json.dumps(payload).encode(),
                    headers={
                        "api-key": settings.BREVO_API_KEY,
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                    },
                    method="POST",
                )
                # No HTTP retries: a timeout can follow successful provider acceptance.
                with urlopen(request, timeout=settings.BREVO_TIMEOUT) as response:
                    result = json.loads(response.read(65536))
                    if (
                        response.status != 201
                        or not isinstance(result, dict)
                        or not isinstance(result.get("messageId"), str)
                        or not result["messageId"]
                    ):
                        raise BrevoError()
                accepted += 1
            except HTTPError as exc:
                error = BrevoError(
                    transient=exc.code == 429 or exc.code >= 500,
                    retry_after=exc.headers.get("Retry-After"),
                )
                exc.close()
                if not self.fail_silently:
                    raise error from None
            except (URLError, OSError, ValueError, BrevoError):
                if not self.fail_silently:
                    raise BrevoError(transient=True) from None
        return accepted
