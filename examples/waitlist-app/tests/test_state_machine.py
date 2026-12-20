"""Equivalence partitioning and boundary-value tests for domain models and state machines."""

from __future__ import annotations

import pytest

from waitlist_app.domain.exceptions import InvalidStateTransitionError, ValidationError
from waitlist_app.domain.models import Event, EventStatus, Registration, RegistrationStatus


@pytest.mark.parametrize("capacity", [0, -1, -100])
def test_event_rejects_non_positive_capacity(capacity: int) -> None:
    with pytest.raises(ValidationError, match="capacity"):
        Event(id="ev-1", title="Launch", capacity=capacity)


def test_event_accepts_minimum_boundary_capacity() -> None:
    event = Event(id="ev-1", title="Solo Session", capacity=1)
    assert event.capacity == 1
    assert event.status == EventStatus.DRAFT


def test_event_rejects_blank_title() -> None:
    with pytest.raises(ValidationError, match="title"):
        Event(id="ev-1", title="   ", capacity=5)


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (EventStatus.DRAFT, EventStatus.OPEN),
        (EventStatus.DRAFT, EventStatus.CANCELLED),
        (EventStatus.OPEN, EventStatus.FULL),
        (EventStatus.OPEN, EventStatus.CANCELLED),
        (EventStatus.FULL, EventStatus.OPEN),
        (EventStatus.FULL, EventStatus.CANCELLED),
    ],
)
def test_valid_event_transitions(start: EventStatus, target: EventStatus) -> None:
    event = Event(id="ev-1", title="Summit", capacity=2, status=start)
    event.transition_to(target)
    assert event.status == target


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (EventStatus.DRAFT, EventStatus.FULL),
        (EventStatus.OPEN, EventStatus.DRAFT),
        (EventStatus.CANCELLED, EventStatus.OPEN),
        (EventStatus.CANCELLED, EventStatus.CANCELLED),
    ],
)
def test_invalid_event_transitions(start: EventStatus, target: EventStatus) -> None:
    event = Event(id="ev-1", title="Summit", capacity=2, status=start)
    with pytest.raises(InvalidStateTransitionError):
        event.transition_to(target)


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (RegistrationStatus.WAITLISTED, RegistrationStatus.PROMOTED),
        (RegistrationStatus.WAITLISTED, RegistrationStatus.CANCELLED),
        (RegistrationStatus.CONFIRMED, RegistrationStatus.CANCELLED),
        (RegistrationStatus.PROMOTED, RegistrationStatus.CANCELLED),
    ],
)
def test_valid_registration_transitions(
    start: RegistrationStatus, target: RegistrationStatus
) -> None:
    reg = Registration(
        id="r-1",
        event_id="ev-1",
        attendee_name="Amina",
        email="Amina@Example.COM ",
        status=start,
    )
    assert reg.email == "amina@example.com"
    reg.transition_to(target)
    assert reg.status == target


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (RegistrationStatus.CONFIRMED, RegistrationStatus.WAITLISTED),
        (RegistrationStatus.CONFIRMED, RegistrationStatus.PROMOTED),
        (RegistrationStatus.CANCELLED, RegistrationStatus.CONFIRMED),
        (RegistrationStatus.CANCELLED, RegistrationStatus.CANCELLED),
    ],
)
def test_invalid_registration_transitions(
    start: RegistrationStatus, target: RegistrationStatus
) -> None:
    reg = Registration(
        id="r-1",
        event_id="ev-1",
        attendee_name="Amina",
        email="amina@example.com",
        status=start,
    )
    with pytest.raises(InvalidStateTransitionError):
        reg.transition_to(target)


@pytest.mark.parametrize("bad_email", ["not-an-email", "@example.com", "user@", ""])
def test_registration_rejects_invalid_email(bad_email: str) -> None:
    with pytest.raises(ValidationError, match="email"):
        Registration(
            id="r-1",
            event_id="ev-1",
            attendee_name="Amina",
            email=bad_email,
            status=RegistrationStatus.CONFIRMED,
        )
