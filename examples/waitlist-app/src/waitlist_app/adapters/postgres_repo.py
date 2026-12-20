"""Postgres EventRepository adapter for Vercel serverless production deployments."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from waitlist_app.domain.models import (
    ACTIVE_REGISTRATION_STATUSES,
    SEAT_HOLDING_STATUSES,
    AttendeeTier,
    Event,
    EventStatus,
    Registration,
    RegistrationStatus,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS registrations (
    seq BIGSERIAL PRIMARY KEY,
    id TEXT NOT NULL,
    event_id TEXT NOT NULL REFERENCES events(id),
    attendee_name TEXT NOT NULL,
    email TEXT NOT NULL,
    tier TEXT NOT NULL,
    status TEXT NOT NULL,
    idempotency_key TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    UNIQUE (event_id, id),
    UNIQUE (event_id, idempotency_key)
);
"""


class PostgresEventRepository:
    """Managed Postgres adapter implementing EventRepository via psycopg 3."""

    def __init__(self, database_url: str) -> None:
        if not database_url:
            raise ValueError("DATABASE_URL must be set when STORAGE_BACKEND=postgres.")
        import psycopg  # Lazy import so local dev/CI work without the postgres extra.

        self._psycopg: Any = psycopg
        self._database_url = database_url
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(_SCHEMA)

    def _connect(self) -> Any:
        return self._psycopg.connect(self._database_url)

    @staticmethod
    def _row_to_registration(row: tuple[Any, ...]) -> Registration:
        seq, reg_id, event_id, name, email, tier, status, idem_key, created_at = row
        parsed_dt = (
            created_at
            if isinstance(created_at, datetime)
            else datetime.fromisoformat(str(created_at))
        )
        return Registration(
            id=str(reg_id),
            event_id=str(event_id),
            attendee_name=str(name),
            email=str(email),
            tier=AttendeeTier(str(tier)),
            status=RegistrationStatus(str(status)),
            idempotency_key=str(idem_key) if idem_key is not None else None,
            created_at=parsed_dt,
            seq=int(seq),
        )

    def save_event(self, event: Event) -> Event:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO events (id, title, capacity, status, created_at)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    title = EXCLUDED.title,
                    capacity = EXCLUDED.capacity,
                    status = EXCLUDED.status
                """,
                (event.id, event.title, event.capacity, event.status.value, event.created_at),
            )
        return event

    def get_event(self, event_id: str) -> Event | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, capacity, status, created_at FROM events WHERE id = %s",
                (event_id,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        ev_id, title, capacity, status, created_at = row
        parsed_dt = (
            created_at
            if isinstance(created_at, datetime)
            else datetime.fromisoformat(str(created_at))
        )
        return Event(
            id=str(ev_id),
            title=str(title),
            capacity=int(capacity),
            status=EventStatus(str(status)),
            created_at=parsed_dt,
        )

    def save_registration(self, registration: Registration) -> Registration:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO registrations (
                    id, event_id, attendee_name, email, tier,
                    status, idempotency_key, created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (event_id, id) DO UPDATE SET
                    attendee_name = EXCLUDED.attendee_name,
                    email = EXCLUDED.email,
                    tier = EXCLUDED.tier,
                    status = EXCLUDED.status,
                    idempotency_key = EXCLUDED.idempotency_key
                RETURNING seq
                """,
                (
                    registration.id,
                    registration.event_id,
                    registration.attendee_name,
                    registration.email,
                    registration.tier.value,
                    registration.status.value,
                    registration.idempotency_key,
                    registration.created_at,
                ),
            )
            row = cur.fetchone()
            if row is not None:
                registration.seq = int(row[0])
        return registration

    def get_registration(self, event_id: str, registration_id: str) -> Registration | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT seq, id, event_id, attendee_name, email, tier,
                       status, idempotency_key, created_at
                FROM registrations
                WHERE event_id = %s AND id = %s
                """,
                (event_id, registration_id),
            )
            row = cur.fetchone()
        return self._row_to_registration(row) if row is not None else None

    def get_registration_by_idempotency_key(
        self, event_id: str, idempotency_key: str
    ) -> Registration | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT seq, id, event_id, attendee_name, email, tier,
                       status, idempotency_key, created_at
                FROM registrations
                WHERE event_id = %s AND idempotency_key = %s
                """,
                (event_id, idempotency_key),
            )
            row = cur.fetchone()
        return self._row_to_registration(row) if row is not None else None

    def get_active_registration_by_email(
        self, event_id: str, email: str
    ) -> Registration | None:
        normalised = email.strip().lower()
        statuses = [status.value for status in ACTIVE_REGISTRATION_STATUSES]
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT seq, id, event_id, attendee_name, email, tier,
                       status, idempotency_key, created_at
                FROM registrations
                WHERE event_id = %s AND email = %s AND status = ANY(%s)
                LIMIT 1
                """,
                (event_id, normalised, statuses),
            )
            row = cur.fetchone()
        return self._row_to_registration(row) if row is not None else None

    def count_active_seats(self, event_id: str) -> int:
        statuses = [status.value for status in SEAT_HOLDING_STATUSES]
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) FROM registrations
                WHERE event_id = %s AND status = ANY(%s)
                """,
                (event_id, statuses),
            )
            row = cur.fetchone()
        return int(row[0]) if row is not None else 0

    def list_waitlisted_registrations(self, event_id: str) -> list[Registration]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT seq, id, event_id, attendee_name, email, tier,
                       status, idempotency_key, created_at
                FROM registrations
                WHERE event_id = %s AND status = %s
                ORDER BY seq ASC
                """,
                (event_id, RegistrationStatus.WAITLISTED.value),
            )
            rows = cur.fetchall()
        return [self._row_to_registration(row) for row in rows]
