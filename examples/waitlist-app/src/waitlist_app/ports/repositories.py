"""Persistence port (Repository pattern)."""

from __future__ import annotations

from typing import Protocol

from waitlist_app.domain.models import Event, Registration


# ANCHOR: event_repository_port
class EventRepository(Protocol):
    """Storage boundary isolating domain logic from SQLite, Postgres, or memory."""

    def save_event(self, event: Event) -> Event:
        """Insert or update an event."""
        ...

    def get_event(self, event_id: str) -> Event | None:
        """Return an event by ID, or None if absent."""
        ...

    def save_registration(self, registration: Registration) -> Registration:
        """Insert or update a registration, assigning a monotonic seq on insert."""
        ...

    def get_registration(self, event_id: str, registration_id: str) -> Registration | None:
        """Return a registration for the given event, or None if absent."""
        ...

    def get_registration_by_idempotency_key(
        self, event_id: str, idempotency_key: str
    ) -> Registration | None:
        """Return an existing registration matching (event_id, idempotency_key)."""
        ...

    def get_active_registration_by_email(
        self, event_id: str, email: str
    ) -> Registration | None:
        """Return an active registration for the normalised email on an event."""
        ...

    def count_active_seats(self, event_id: str) -> int:
        """Count registrations holding a seat (CONFIRMED or PROMOTED)."""
        ...

    def list_waitlisted_registrations(self, event_id: str) -> list[Registration]:
        """Return all WAITLISTED registrations ordered by insertion sequence."""
        ...
# ANCHOR_END: event_repository_port
