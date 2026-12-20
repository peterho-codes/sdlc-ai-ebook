"""Notification event models and ports (Observer + Adapter patterns)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from waitlist_app.domain.models import utc_now


class NotificationEventType(StrEnum):
    EVENT_CREATED = "EVENT_CREATED"
    EVENT_OPENED = "EVENT_OPENED"
    EVENT_CANCELLED = "EVENT_CANCELLED"
    REGISTRATION_CONFIRMED = "REGISTRATION_CONFIRMED"
    REGISTRATION_WAITLISTED = "REGISTRATION_WAITLISTED"
    REGISTRATION_PROMOTED = "REGISTRATION_PROMOTED"
    REGISTRATION_CANCELLED = "REGISTRATION_CANCELLED"


@dataclass(frozen=True)
class NotificationEvent:
    """Immutable audit record emitted on every meaningful domain transition (NFR-3)."""

    event_type: NotificationEventType
    event_id: str
    registration_id: str | None = None
    recipient_email: str | None = None
    occurred_at: datetime = field(default_factory=utc_now)


class NotificationObserver(Protocol):
    """Subscriber notified by WaitlistService after state transitions."""

    def notify(self, event: NotificationEvent) -> None: ...


class NotificationAdapter(Protocol):
    """Transport-specific adapter (console, email, webhook) invoked by an observer."""

    def send(self, event: NotificationEvent) -> None: ...
