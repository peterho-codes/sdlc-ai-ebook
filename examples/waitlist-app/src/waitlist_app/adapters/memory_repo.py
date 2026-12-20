"""In-memory EventRepository adapter for fast tests and zero-setup local runs."""

from __future__ import annotations

from copy import deepcopy

from waitlist_app.domain.models import (
    ACTIVE_REGISTRATION_STATUSES,
    SEAT_HOLDING_STATUSES,
    Event,
    Registration,
    RegistrationStatus,
)


class InMemoryEventRepository:
    """Thread-unsafe, single-process dictionary repository implementing EventRepository."""

    def __init__(self) -> None:
        self._events: dict[str, Event] = {}
        self._registrations: dict[tuple[str, str], Registration] = {}
        self._next_seq: int = 1

    def save_event(self, event: Event) -> Event:
        stored = deepcopy(event)
        self._events[stored.id] = stored
        return deepcopy(stored)

    def get_event(self, event_id: str) -> Event | None:
        event = self._events.get(event_id)
        return deepcopy(event) if event is not None else None

    def save_registration(self, registration: Registration) -> Registration:
        key = (registration.event_id, registration.id)
        existing = self._registrations.get(key)
        stored = deepcopy(registration)
        if existing is not None and existing.seq is not None:
            stored.seq = existing.seq
        elif stored.seq is None:
            stored.seq = self._next_seq
            self._next_seq += 1
        self._registrations[key] = stored
        return deepcopy(stored)

    def get_registration(self, event_id: str, registration_id: str) -> Registration | None:
        reg = self._registrations.get((event_id, registration_id))
        return deepcopy(reg) if reg is not None else None

    def get_registration_by_idempotency_key(
        self, event_id: str, idempotency_key: str
    ) -> Registration | None:
        for reg in self._registrations.values():
            if reg.event_id == event_id and reg.idempotency_key == idempotency_key:
                return deepcopy(reg)
        return None

    def get_active_registration_by_email(
        self, event_id: str, email: str
    ) -> Registration | None:
        normalised = email.strip().lower()
        for reg in self._registrations.values():
            if (
                reg.event_id == event_id
                and reg.email == normalised
                and reg.status in ACTIVE_REGISTRATION_STATUSES
            ):
                return deepcopy(reg)
        return None

    def count_active_seats(self, event_id: str) -> int:
        return sum(
            1
            for reg in self._registrations.values()
            if reg.event_id == event_id and reg.status in SEAT_HOLDING_STATUSES
        )

    def list_waitlisted_registrations(self, event_id: str) -> list[Registration]:
        waitlisted = [
            deepcopy(reg)
            for reg in self._registrations.values()
            if reg.event_id == event_id and reg.status == RegistrationStatus.WAITLISTED
        ]
        waitlisted.sort(
            key=lambda r: (r.seq if r.seq is not None else 0, r.created_at, r.id)
        )
        return waitlisted
