"""Preserve outbox backoff while honoring provider Retry-After, without HTTP retries."""

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime


def provider_retry_delay(error):
    value = getattr(error, "retry_after", None)
    if not value:
        return 0
    try:
        delay = int(value)
    except (TypeError, ValueError):
        try:
            delay = (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            return 0
    return max(0, delay)
