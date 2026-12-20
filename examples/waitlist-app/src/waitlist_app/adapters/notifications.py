"""Notification observers and adapters (Observer + Adapter patterns)."""

from __future__ import annotations

import logging

from waitlist_app.ports.notifications import NotificationAdapter, NotificationEvent

logger = logging.getLogger(__name__)


class ConsoleNotificationAdapter:
    """Structured logging adapter suitable for local development and serverless stdout."""

    def send(self, event: NotificationEvent) -> None:
        logger.info(
            "notification event_type=%s event_id=%s registration_id=%s recipient=%s",
            event.event_type.value,
            event.event_id,
            event.registration_id,
            event.recipient_email,
        )


class AdapterNotificationObserver:
    """Bridges WaitlistService observer notifications to any NotificationAdapter."""

    def __init__(self, adapter: NotificationAdapter) -> None:
        self._adapter = adapter

    def notify(self, event: NotificationEvent) -> None:
        self._adapter.send(event)


class InMemoryNotificationSpy:
    """Test double capturing emitted NotificationEvents for audit assertions (NFR-3)."""

    def __init__(self) -> None:
        self.events: list[NotificationEvent] = []

    def notify(self, event: NotificationEvent) -> None:
        self.events.append(event)
