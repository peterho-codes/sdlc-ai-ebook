"""Acceptance tests mapping directly to UC-1..UC-4 and NFR-2/NFR-3."""

from __future__ import annotations

import pytest

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.adapters.notifications import InMemoryNotificationSpy
from waitlist_app.domain.exceptions import (
    DuplicateRegistrationError,
    InvalidStateTransitionError,
    NotFoundError,
)
from waitlist_app.domain.models import EventStatus, RegistrationStatus
from waitlist_app.ports.notifications import NotificationEventType
from waitlist_app.services.waitlist_service import WaitlistService


def _build_service() -> tuple[WaitlistService, InMemoryNotificationSpy]:
    spy = InMemoryNotificationSpy()
    svc = WaitlistService(repository=InMemoryEventRepository(), observers=[spy])
    return svc, spy


def test_full_waitlist_and_fifo_promotion_flow() -> None:
    svc, spy = _build_service()
    event = svc.create_event("Systems Design Clinic", capacity=1)
    assert event.status == EventStatus.DRAFT

    event = svc.open_event(event.id)
    assert event.status == EventStatus.OPEN

    r1, replay1 = svc.register(event.id, "Alice", "alice@example.com", idempotency_key="k1")
    assert replay1 is False
    assert r1.status == RegistrationStatus.CONFIRMED
    assert svc.get_event(event.id).status == EventStatus.FULL

    r2, _ = svc.register(event.id, "Bob", "bob@example.com", idempotency_key="k2")
    r3, _ = svc.register(event.id, "Cara", "cara@example.com", idempotency_key="k3")
    assert r2.status == RegistrationStatus.WAITLISTED
    assert r3.status == RegistrationStatus.WAITLISTED

    cancelled = svc.cancel_registration(event.id, r1.id)
    assert cancelled.status == RegistrationStatus.CANCELLED
    assert svc.get_event(event.id).status == EventStatus.FULL

    types = [n.event_type for n in spy.events]
    assert NotificationEventType.REGISTRATION_CONFIRMED in types
    assert NotificationEventType.REGISTRATION_WAITLISTED in types
    assert NotificationEventType.REGISTRATION_PROMOTED in types
    assert NotificationEventType.REGISTRATION_CANCELLED in types

    promoted_notifications = [
        n for n in spy.events if n.event_type == NotificationEventType.REGISTRATION_PROMOTED
    ]
    assert len(promoted_notifications) == 1
    assert promoted_notifications[0].registration_id == r2.id


def test_cancel_last_seat_with_empty_waitlist_reopens_event() -> None:
    svc, _ = _build_service()
    event = svc.open_event(svc.create_event("Briefing", capacity=1).id)
    r1, _ = svc.register(event.id, "Alice", "alice@example.com")
    assert svc.get_event(event.id).status == EventStatus.FULL

    svc.cancel_registration(event.id, r1.id)
    assert svc.get_event(event.id).status == EventStatus.OPEN


def test_idempotency_replay_returns_original_without_extra_notifications() -> None:
    svc, spy = _build_service()
    event = svc.open_event(svc.create_event("Workshop", capacity=1).id)

    first, is_replay_1 = svc.register(
        event.id, "Alice", "alice@example.com", idempotency_key="req-abc"
    )
    count_after_first = len(spy.events)

    second, is_replay_2 = svc.register(
        event.id, "Alice", "alice@example.com", idempotency_key="req-abc"
    )

    assert is_replay_1 is False
    assert is_replay_2 is True
    assert first.id == second.id
    assert len(spy.events) == count_after_first
    assert svc.count_active_seats(event.id) == 1


def test_duplicate_active_email_rejected_with_conflict() -> None:
    svc, _ = _build_service()
    event = svc.open_event(svc.create_event("Workshop", capacity=2).id)
    svc.register(event.id, "Alice", "alice@example.com")

    with pytest.raises(DuplicateRegistrationError):
        svc.register(event.id, "Alice Duplicate", "ALICE@example.com")


def test_cannot_register_for_draft_or_cancelled_event() -> None:
    svc, _ = _build_service()
    draft = svc.create_event("Draft Event", capacity=2)
    with pytest.raises(InvalidStateTransitionError):
        svc.register(draft.id, "Alice", "alice@example.com")

    cancelled = svc.cancel_event(draft.id)
    assert cancelled.status == EventStatus.CANCELLED
    with pytest.raises(InvalidStateTransitionError):
        svc.register(cancelled.id, "Alice", "alice@example.com")


def test_missing_event_and_registration_raise_not_found() -> None:
    svc, _ = _build_service()
    with pytest.raises(NotFoundError):
        svc.get_event("does-not-exist")

    event = svc.open_event(svc.create_event("Workshop", capacity=1).id)
    with pytest.raises(NotFoundError):
        svc.cancel_registration(event.id, "missing-reg")
