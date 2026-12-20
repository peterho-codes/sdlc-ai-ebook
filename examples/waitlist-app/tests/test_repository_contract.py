"""Contract tests verifying identical behaviour across EventRepository adapters."""

from __future__ import annotations

import pytest

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.adapters.sqlite_repo import SQLiteEventRepository
from waitlist_app.domain.models import Event, EventStatus, Registration, RegistrationStatus
from waitlist_app.ports.repositories import EventRepository


@pytest.fixture(params=["memory", "sqlite"])
def repo(request: pytest.FixtureRequest) -> EventRepository:
    if request.param == "memory":
        return InMemoryEventRepository()
    return SQLiteEventRepository(":memory:")


def test_event_save_get_and_update(repo: EventRepository) -> None:
    event = Event(id="ev-1", title="API Workshop", capacity=2, status=EventStatus.DRAFT)
    repo.save_event(event)

    loaded = repo.get_event("ev-1")
    assert loaded is not None
    assert loaded.title == "API Workshop"
    assert loaded.status == EventStatus.DRAFT

    loaded.transition_to(EventStatus.OPEN)
    repo.save_event(loaded)

    updated = repo.get_event("ev-1")
    assert updated is not None
    assert updated.status == EventStatus.OPEN


def test_registration_counts_idempotency_and_fifo_order(repo: EventRepository) -> None:
    event = Event(id="ev-1", title="API Workshop", capacity=1, status=EventStatus.OPEN)
    repo.save_event(event)

    r1 = repo.save_registration(
        Registration(
            id="r-1",
            event_id="ev-1",
            attendee_name="First",
            email="first@example.com",
            status=RegistrationStatus.CONFIRMED,
            idempotency_key="key-1",
        )
    )
    r2 = repo.save_registration(
        Registration(
            id="r-2",
            event_id="ev-1",
            attendee_name="Second",
            email="second@example.com",
            status=RegistrationStatus.WAITLISTED,
            idempotency_key="key-2",
        )
    )
    r3 = repo.save_registration(
        Registration(
            id="r-3",
            event_id="ev-1",
            attendee_name="Third",
            email="third@example.com",
            status=RegistrationStatus.WAITLISTED,
        )
    )

    assert repo.count_active_seats("ev-1") == 1
    assert repo.get_registration_by_idempotency_key("ev-1", "key-1") is not None
    assert repo.get_registration_by_idempotency_key("ev-1", "missing") is None
    assert repo.get_active_registration_by_email("ev-1", "FIRST@EXAMPLE.COM") is not None

    waitlisted = repo.list_waitlisted_registrations("ev-1")
    assert [r.id for r in waitlisted] == [r2.id, r3.id]

    assert r1.seq is not None and r2.seq is not None and r3.seq is not None
    assert r1.seq < r2.seq < r3.seq

    r2.transition_to(RegistrationStatus.PROMOTED)
    repo.save_registration(r2)
    assert repo.count_active_seats("ev-1") == 2
    assert [r.id for r in repo.list_waitlisted_registrations("ev-1")] == [r3.id]
