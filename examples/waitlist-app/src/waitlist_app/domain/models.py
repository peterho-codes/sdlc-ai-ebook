"""Domain models and lifecycle transition rules."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum

from waitlist_app.domain.exceptions import InvalidStateTransitionError, ValidationError


def utc_now() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(tz=UTC)


class EventStatus(StrEnum):
    DRAFT = "DRAFT"
    OPEN = "OPEN"
    FULL = "FULL"
    CANCELLED = "CANCELLED"


class RegistrationStatus(StrEnum):
    CONFIRMED = "CONFIRMED"
    WAITLISTED = "WAITLISTED"
    PROMOTED = "PROMOTED"
    CANCELLED = "CANCELLED"


class AttendeeTier(StrEnum):
    STANDARD = "STANDARD"
    VIP = "VIP"


ALLOWED_EVENT_TRANSITIONS: dict[EventStatus, frozenset[EventStatus]] = {
    EventStatus.DRAFT: frozenset({EventStatus.OPEN, EventStatus.CANCELLED}),
    EventStatus.OPEN: frozenset({EventStatus.FULL, EventStatus.CANCELLED}),
    EventStatus.FULL: frozenset({EventStatus.OPEN, EventStatus.CANCELLED}),
    EventStatus.CANCELLED: frozenset(),
}

ALLOWED_REGISTRATION_TRANSITIONS: dict[RegistrationStatus, frozenset[RegistrationStatus]] = {
    RegistrationStatus.CONFIRMED: frozenset({RegistrationStatus.CANCELLED}),
    RegistrationStatus.WAITLISTED: frozenset(
        {RegistrationStatus.PROMOTED, RegistrationStatus.CANCELLED}
    ),
    RegistrationStatus.PROMOTED: frozenset({RegistrationStatus.CANCELLED}),
    RegistrationStatus.CANCELLED: frozenset(),
}

SEAT_HOLDING_STATUSES: frozenset[RegistrationStatus] = frozenset(
    {RegistrationStatus.CONFIRMED, RegistrationStatus.PROMOTED}
)

ACTIVE_REGISTRATION_STATUSES: frozenset[RegistrationStatus] = frozenset(
    {
        RegistrationStatus.CONFIRMED,
        RegistrationStatus.WAITLISTED,
        RegistrationStatus.PROMOTED,
    }
)


def validate_event_transition(current: EventStatus, target: EventStatus) -> None:
    """Raise InvalidStateTransitionError if moving current -> target is disallowed."""
    if target not in ALLOWED_EVENT_TRANSITIONS[current]:
        raise InvalidStateTransitionError(
            f"Cannot transition event from {current.value} to {target.value}."
        )


def validate_registration_transition(
    current: RegistrationStatus, target: RegistrationStatus
) -> None:
    """Raise InvalidStateTransitionError if moving current -> target is disallowed."""
    if target not in ALLOWED_REGISTRATION_TRANSITIONS[current]:
        raise InvalidStateTransitionError(
            f"Cannot transition registration from {current.value} to {target.value}."
        )


@dataclass
class Event:
    """An event with fixed seat capacity."""

    id: str
    title: str
    capacity: int
    status: EventStatus = EventStatus.DRAFT
    created_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValidationError("Event title must not be empty.")
        if self.capacity < 1:
            raise ValidationError("Event capacity must be at least 1.")

    def transition_to(self, target: EventStatus) -> None:
        validate_event_transition(self.status, target)
        self.status = target


@dataclass
class Registration:
    """An attendee's registration or waitlist entry for an event."""

    id: str
    event_id: str
    attendee_name: str
    email: str
    status: RegistrationStatus
    tier: AttendeeTier = AttendeeTier.STANDARD
    idempotency_key: str | None = None
    created_at: datetime = field(default_factory=utc_now)
    seq: int | None = None

    def __post_init__(self) -> None:
        self.email = self.email.strip().lower()
        if not self.attendee_name.strip():
            raise ValidationError("Attendee name must not be empty.")
        if "@" not in self.email or self.email.startswith("@") or self.email.endswith("@"):
            raise ValidationError("A valid email address is required.")

    def holds_seat(self) -> bool:
        return self.status in SEAT_HOLDING_STATUSES

    def is_active(self) -> bool:
        return self.status in ACTIVE_REGISTRATION_STATUSES

    def transition_to(self, target: RegistrationStatus) -> None:
        validate_registration_transition(self.status, target)
        self.status = target
