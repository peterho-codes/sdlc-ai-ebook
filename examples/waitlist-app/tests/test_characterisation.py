"""Characterisation tests locking v1 HTTP response schemas before Part III agentic changes."""

from __future__ import annotations

from fastapi.testclient import TestClient

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.api.app import create_app
from waitlist_app.services.waitlist_service import WaitlistService

ORGANISER_HEADERS = {"X-API-Key": "dev-organiser-key"}
ATTENDEE_HEADERS = {"X-API-Key": "dev-attendee-key"}


def test_v1_event_and_registration_response_shapes() -> None:
    client = TestClient(create_app(service=WaitlistService(repository=InMemoryEventRepository())))

    event_resp = client.post(
        "/events",
        json={"title": "Golden Check", "capacity": 1},
        headers=ORGANISER_HEADERS,
    )
    assert event_resp.status_code == 201
    event_body = event_resp.json()
    assert set(event_body.keys()) == {
        "id",
        "title",
        "capacity",
        "status",
        "active_seats",
        "created_at",
    }
    assert event_body["status"] == "DRAFT"
    assert event_body["active_seats"] == 0

    event_id = event_body["id"]
    client.post(f"/events/{event_id}/open", headers=ORGANISER_HEADERS)

    reg_resp = client.post(
        f"/events/{event_id}/registrations",
        json={"attendee_name": "Farah", "email": "farah@example.com"},
        headers={**ATTENDEE_HEADERS, "Idempotency-Key": "gold-1"},
    )
    assert reg_resp.status_code == 201
    reg_body = reg_resp.json()
    assert set(reg_body.keys()) == {
        "id",
        "event_id",
        "attendee_name",
        "email",
        "tier",
        "status",
        "idempotency_key",
        "created_at",
    }
    assert reg_body["tier"] == "STANDARD"
    assert reg_body["status"] == "CONFIRMED"
    assert reg_body["idempotency_key"] == "gold-1"
