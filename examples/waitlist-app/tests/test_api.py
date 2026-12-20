"""FastAPI integration tests and AppSec baseline checks (NFR-2, NFR-4)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.api.app import create_app
from waitlist_app.services.waitlist_service import WaitlistService

ORGANISER_HEADERS = {"X-API-Key": "dev-organiser-key"}
ATTENDEE_HEADERS = {"X-API-Key": "dev-attendee-key"}


def _client() -> TestClient:
    service = WaitlistService(repository=InMemoryEventRepository())
    return TestClient(create_app(service=service))


def test_health_is_public() -> None:
    client = _client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_missing_and_invalid_api_key_return_401() -> None:
    client = _client()
    assert client.post("/events", json={"title": "E", "capacity": 1}).status_code == 401
    assert (
        client.post(
            "/events",
            json={"title": "E", "capacity": 1},
            headers={"X-API-Key": "wrong-key"},
        ).status_code
        == 401
    )


def test_attendee_cannot_perform_organiser_actions() -> None:
    client = _client()
    resp = client.post(
        "/events",
        json={"title": "Restricted Event", "capacity": 5},
        headers=ATTENDEE_HEADERS,
    )
    assert resp.status_code == 403

    created = client.post(
        "/events",
        json={"title": "Restricted Event", "capacity": 5},
        headers=ORGANISER_HEADERS,
    )
    event_id = created.json()["id"]
    assert client.post(f"/events/{event_id}/open", headers=ATTENDEE_HEADERS).status_code == 403
    assert client.post(f"/events/{event_id}/cancel", headers=ATTENDEE_HEADERS).status_code == 403


def test_invalid_capacity_returns_422() -> None:
    client = _client()
    resp = client.post(
        "/events",
        json={"title": "Bad Capacity", "capacity": 0},
        headers=ORGANISER_HEADERS,
    )
    assert resp.status_code == 422


def test_end_to_end_registration_idempotency_and_cancellation() -> None:
    client = _client()
    created = client.post(
        "/events",
        json={"title": "Town Hall", "capacity": 1},
        headers=ORGANISER_HEADERS,
    )
    assert created.status_code == 201
    event_id = created.json()["id"]

    opened = client.post(f"/events/{event_id}/open", headers=ORGANISER_HEADERS)
    assert opened.status_code == 200
    assert opened.json()["status"] == "OPEN"

    headers_k1 = {**ATTENDEE_HEADERS, "Idempotency-Key": "idem-1"}
    r1 = client.post(
        f"/events/{event_id}/registrations",
        json={"attendee_name": "Nadia", "email": "nadia@example.com"},
        headers=headers_k1,
    )
    assert r1.status_code == 201
    assert r1.json()["status"] == "CONFIRMED"

    r1_replay = client.post(
        f"/events/{event_id}/registrations",
        json={"attendee_name": "Nadia", "email": "nadia@example.com"},
        headers=headers_k1,
    )
    assert r1_replay.status_code == 200
    assert r1_replay.json()["id"] == r1.json()["id"]

    r2 = client.post(
        f"/events/{event_id}/registrations",
        json={"attendee_name": "Omar", "email": "omar@example.com"},
        headers={**ATTENDEE_HEADERS, "Idempotency-Key": "idem-2"},
    )
    assert r2.status_code == 201
    assert r2.json()["status"] == "WAITLISTED"

    cancelled = client.delete(
        f"/events/{event_id}/registrations/{r1.json()['id']}",
        headers=ATTENDEE_HEADERS,
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"
