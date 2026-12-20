"""FastAPI HTTP interface for the Event Sign-up & Waitlist Service."""

from __future__ import annotations

import hmac
import os
from datetime import datetime
from enum import StrEnum

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from waitlist_app.domain.exceptions import (
    AuthenticationError,
    DuplicateRegistrationError,
    ForbiddenError,
    InvalidStateTransitionError,
    NotFoundError,
    ValidationError,
)
from waitlist_app.domain.models import (
    AttendeeTier,
    Event,
    EventStatus,
    Registration,
    RegistrationStatus,
)
from waitlist_app.factory import create_waitlist_service
from waitlist_app.services.waitlist_service import WaitlistService


class Role(StrEnum):
    ORGANISER = "organiser"
    ATTENDEE = "attendee"


class CreateEventRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    capacity: int = Field(ge=1, le=100_000)


class EventResponse(BaseModel):
    id: str
    title: str
    capacity: int
    status: EventStatus
    active_seats: int
    created_at: datetime


class CreateRegistrationRequest(BaseModel):
    attendee_name: str = Field(min_length=1, max_length=200)
    email: str = Field(min_length=3, max_length=254)
    tier: AttendeeTier = AttendeeTier.STANDARD


class RegistrationResponse(BaseModel):
    id: str
    event_id: str
    attendee_name: str
    email: str
    tier: AttendeeTier
    status: RegistrationStatus
    idempotency_key: str | None
    created_at: datetime


def _to_event_response(event: Event, active_seats: int) -> EventResponse:
    return EventResponse(
        id=event.id,
        title=event.title,
        capacity=event.capacity,
        status=event.status,
        active_seats=active_seats,
        created_at=event.created_at,
    )


def _to_registration_response(reg: Registration) -> RegistrationResponse:
    return RegistrationResponse(
        id=reg.id,
        event_id=reg.event_id,
        attendee_name=reg.attendee_name,
        email=reg.email,
        tier=reg.tier,
        status=reg.status,
        idempotency_key=reg.idempotency_key,
        created_at=reg.created_at,
    )


def _resolve_role(api_key: str | None) -> Role:
    if not api_key:
        raise AuthenticationError("Missing X-API-Key header.")
    organiser_key = os.getenv("ORGANISER_API_KEY", "dev-organiser-key")
    attendee_key = os.getenv("ATTENDEE_API_KEY", "dev-attendee-key")
    if hmac.compare_digest(api_key, organiser_key):
        return Role.ORGANISER
    if hmac.compare_digest(api_key, attendee_key):
        return Role.ATTENDEE
    raise AuthenticationError("Invalid API key.")


def require_authenticated(x_api_key: str | None = Header(default=None)) -> Role:
    return _resolve_role(x_api_key)


def require_organiser(role: Role = Depends(require_authenticated)) -> Role:  # noqa: B008
    if role != Role.ORGANISER:
        raise ForbiddenError("Organiser role required for this action.")
    return role


def create_app(service: WaitlistService | None = None) -> FastAPI:
    """Create and configure a FastAPI instance with injected or factory-built service."""
    app = FastAPI(title="Event Sign-up & Waitlist Service", version="0.1.0")
    svc = service or create_waitlist_service()

    @app.exception_handler(AuthenticationError)
    async def _auth_error(_request: object, exc: AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": str(exc)})

    @app.exception_handler(ForbiddenError)
    async def _forbidden_error(_request: object, exc: ForbiddenError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": str(exc)})

    @app.exception_handler(NotFoundError)
    async def _not_found(_request: object, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})

    @app.exception_handler(InvalidStateTransitionError)
    @app.exception_handler(DuplicateRegistrationError)
    async def _conflict(_request: object, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})

    @app.exception_handler(ValidationError)
    async def _validation(_request: object, exc: ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"detail": str(exc)}
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(
        "/events",
        response_model=EventResponse,
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_organiser)],
    )
    def create_event(payload: CreateEventRequest) -> EventResponse:
        event = svc.create_event(title=payload.title, capacity=payload.capacity)
        return _to_event_response(event, svc.count_active_seats(event.id))

    @app.get(
        "/events/{event_id}",
        response_model=EventResponse,
        dependencies=[Depends(require_authenticated)],
    )
    def get_event(event_id: str) -> EventResponse:
        event = svc.get_event(event_id)
        return _to_event_response(event, svc.count_active_seats(event.id))

    @app.post(
        "/events/{event_id}/open",
        response_model=EventResponse,
        dependencies=[Depends(require_organiser)],
    )
    def open_event(event_id: str) -> EventResponse:
        event = svc.open_event(event_id)
        return _to_event_response(event, svc.count_active_seats(event.id))

    @app.post(
        "/events/{event_id}/cancel",
        response_model=EventResponse,
        dependencies=[Depends(require_organiser)],
    )
    def cancel_event(event_id: str) -> EventResponse:
        event = svc.cancel_event(event_id)
        return _to_event_response(event, svc.count_active_seats(event.id))

    @app.post(
        "/events/{event_id}/registrations",
        response_model=RegistrationResponse,
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_authenticated)],
    )
    def register_attendee(
        event_id: str,
        payload: CreateRegistrationRequest,
        response: Response,
        idempotency_key: str | None = Header(default=None),
    ) -> RegistrationResponse:
        try:
            registration, is_replay = svc.register(
                event_id=event_id,
                attendee_name=payload.attendee_name,
                email=payload.email,
                tier=payload.tier,
                idempotency_key=idempotency_key,
            )
        except ValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
            ) from exc
        if is_replay:
            response.status_code = status.HTTP_200_OK
        return _to_registration_response(registration)

    @app.delete(
        "/events/{event_id}/registrations/{registration_id}",
        response_model=RegistrationResponse,
        dependencies=[Depends(require_authenticated)],
    )
    def cancel_registration(event_id: str, registration_id: str) -> RegistrationResponse:
        registration = svc.cancel_registration(event_id, registration_id)
        return _to_registration_response(registration)

    return app


app = create_app()
