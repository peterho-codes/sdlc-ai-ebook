"""Application service implementing UC-1 through UC-4."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import uuid4

from waitlist_app.domain.exceptions import DuplicateRegistrationError, NotFoundError
from waitlist_app.domain.exceptions import InvalidStateTransitionError
from waitlist_app.domain.models import (
    AttendeeTier,
    Event,
    EventStatus,
    Registration,
    RegistrationStatus,
)
from waitlist_app.domain.strategies import FifoPromotionStrategy, PromotionStrategy
from waitlist_app.ports.notifications import (
    NotificationEvent,
    NotificationEventType,
    NotificationObserver,
)
from waitlist_app.ports.repositories import EventRepository


class WaitlistService:
    """Orchestrates event lifecycle, registrations, idempotency, and waitlist promotion."""

    def __init__(
        self,
        repository: EventRepository,
        promotion_strategy: PromotionStrategy | None = None,
        observers: Sequence[NotificationObserver] | None = None,
    ) -> None:
        self._repo = repository
        self._strategy: PromotionStrategy = promotion_strategy or FifoPromotionStrategy()
        self._observers: list[NotificationObserver] = list(observers or [])

    def _emit(
        self,
        event_type: NotificationEventType,
        event_id: str,
        registration: Registration | None = None,
    ) -> None:
        payload = NotificationEvent(
            event_type=event_type,
            event_id=event_id,
            registration_id=registration.id if registration is not None else None,
            recipient_email=registration.email if registration is not None else None,
        )
        for observer in self._observers:
            observer.notify(payload)

    def create_event(self, title: str, capacity: int) -> Event:
        event = Event(id=uuid4().hex, title=title, capacity=capacity, status=EventStatus.DRAFT)
        saved = self._repo.save_event(event)
        self._emit(NotificationEventType.EVENT_CREATED, saved.id)
        return saved

    def get_event(self, event_id: str) -> Event:
        event = self._repo.get_event(event_id)
        if event is None:
            raise NotFoundError(f"Event '{event_id}' not found.")
        return event

    def open_event(self, event_id: str) -> Event:
        event = self.get_event(event_id)
        event.transition_to(EventStatus.OPEN)
        saved = self._repo.save_event(event)
        self._emit(NotificationEventType.EVENT_OPENED, saved.id)
        return saved

    def cancel_event(self, event_id: str) -> Event:
        event = self.get_event(event_id)
        event.transition_to(EventStatus.CANCELLED)
        saved = self._repo.save_event(event)
        self._emit(NotificationEventType.EVENT_CANCELLED, saved.id)
        return saved

    def register(
        self,
        event_id: str,
        attendee_name: str,
        email: str,
        tier: AttendeeTier = AttendeeTier.STANDARD,
        idempotency_key: str | None = None,
    ) -> tuple[Registration, bool]:
        """Register an attendee. Returns (registration, is_replay)."""
        event = self.get_event(event_id)

        if idempotency_key:
            existing_idem = self._repo.get_registration_by_idempotency_key(
                event_id, idempotency_key
            )
            if existing_idem is not None:
                return existing_idem, True

        if event.status not in {EventStatus.OPEN, EventStatus.FULL}:
            raise InvalidStateTransitionError(
                f"Cannot register while event status is {event.status.value}."
            )

        normalised_email = email.strip().lower()
        existing_email = self._repo.get_active_registration_by_email(event_id, normalised_email)
        if existing_email is not None:
            raise DuplicateRegistrationError(
                f"Email '{normalised_email}' already has an active registration for this event."
            )

        active_seats = self._repo.count_active_seats(event_id)
        if active_seats < event.capacity:
            status = RegistrationStatus.CONFIRMED
            notif_type = NotificationEventType.REGISTRATION_CONFIRMED
        else:
            status = RegistrationStatus.WAITLISTED
            notif_type = NotificationEventType.REGISTRATION_WAITLISTED

        registration = Registration(
            id=uuid4().hex,
            event_id=event_id,
            attendee_name=attendee_name,
            email=normalised_email,
            status=status,
            tier=tier,
            idempotency_key=idempotency_key,
        )
        saved = self._repo.save_registration(registration)

        if status == RegistrationStatus.CONFIRMED and active_seats + 1 >= event.capacity:
            event.transition_to(EventStatus.FULL)
            self._repo.save_event(event)

        self._emit(notif_type, event_id, saved)
        return saved, False

    def cancel_registration(self, event_id: str, registration_id: str) -> Registration:
        event = self.get_event(event_id)
        registration = self._repo.get_registration(event_id, registration_id)
        if registration is None:
            raise NotFoundError(
                f"Registration '{registration_id}' not found for event '{event_id}'."
            )

        held_seat = registration.holds_seat()
        registration.transition_to(RegistrationStatus.CANCELLED)
        cancelled = self._repo.save_registration(registration)

        if held_seat and event.status != EventStatus.CANCELLED:
            waitlisted = self._repo.list_waitlisted_registrations(event_id)
            candidate = self._strategy.select_next(waitlisted)
            if candidate is not None:
                candidate.transition_to(RegistrationStatus.PROMOTED)
                promoted = self._repo.save_registration(candidate)
                self._emit(NotificationEventType.REGISTRATION_PROMOTED, event_id, promoted)
            elif event.status == EventStatus.FULL:
                event.transition_to(EventStatus.OPEN)
                self._repo.save_event(event)

        self._emit(NotificationEventType.REGISTRATION_CANCELLED, event_id, cancelled)
        return cancelled

    def count_active_seats(self, event_id: str) -> int:
        return self._repo.count_active_seats(event_id)
