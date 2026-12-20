"""SQLite EventRepository adapter for local persistence and SQL contract checks."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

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
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS registrations (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    id TEXT NOT NULL,
    event_id TEXT NOT NULL,
    attendee_name TEXT NOT NULL,
    email TEXT NOT NULL,
    tier TEXT NOT NULL,
    status TEXT NOT NULL,
    idempotency_key TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (event_id, id),
    UNIQUE (event_id, idempotency_key),
    FOREIGN KEY (event_id) REFERENCES events(id)
);
"""


class SQLiteEventRepository:
    """Stdlib sqlite3 repository implementing EventRepository with parameterised SQL."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def save_event(self, event: Event) -> Event:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO events (id, title, capacity, status, created_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    capacity = excluded.capacity,
                    status = excluded.status
                """,
                (
                    event.id,
                    event.title,
                    event.capacity,
                    event.status.value,
                    event.created_at.isoformat(),
                ),
            )
        return event

    def get_event(self, event_id: str) -> Event | None:
        row = self._conn.execute(
            "SELECT id, title, capacity, status, created_at FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()
        if row is None:
            return None
        return Event(
            id=str(row["id"]),
            title=str(row["title"]),
            capacity=int(row["capacity"]),
            status=EventStatus(str(row["status"])),
            created_at=datetime.fromisoformat(str(row["created_at"])),
        )

    def save_registration(self, registration: Registration) -> Registration:
        with self._conn:
            existing = self._conn.execute(
                "SELECT seq FROM registrations WHERE event_id = ? AND id = ?",
                (registration.event_id, registration.id),
            ).fetchone()
            if existing is None:
                cursor = self._conn.execute(
                    """
                    INSERT INTO registrations (
                        id, event_id, attendee_name, email, tier,
                        status, idempotency_key, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        registration.id,
                        registration.event_id,
                        registration.attendee_name,
                        registration.email,
                        registration.tier.value,
                        registration.status.value,
                        registration.idempotency_key,
                        registration.created_at.isoformat(),
                    ),
                )
                registration.seq = cursor.lastrowid
            else:
                self._conn.execute(
                    """
                    UPDATE registrations
                    SET attendee_name = ?,
                        email = ?,
                        tier = ?,
                        status = ?,
                        idempotency_key = ?
                    WHERE event_id = ? AND id = ?
                    """,
                    (
                        registration.attendee_name,
                        registration.email,
                        registration.tier.value,
                        registration.status.value,
                        registration.idempotency_key,
                        registration.event_id,
                        registration.id,
                    ),
                )
                registration.seq = int(existing["seq"])
        return registration

    @staticmethod
    def _row_to_registration(row: sqlite3.Row) -> Registration:
        return Registration(
            id=str(row["id"]),
            event_id=str(row["event_id"]),
            attendee_name=str(row["attendee_name"]),
            email=str(row["email"]),
            tier=AttendeeTier(str(row["tier"])),
            status=RegistrationStatus(str(row["status"])),
            idempotency_key=(
                str(row["idempotency_key"]) if row["idempotency_key"] is not None else None
            ),
            created_at=datetime.fromisoformat(str(row["created_at"])),
            seq=int(row["seq"]),
        )

    def get_registration(self, event_id: str, registration_id: str) -> Registration | None:
        row = self._conn.execute(
            """
            SELECT seq, id, event_id, attendee_name, email, tier,
                   status, idempotency_key, created_at
            FROM registrations
            WHERE event_id = ? AND id = ?
            """,
            (event_id, registration_id),
        ).fetchone()
        return self._row_to_registration(row) if row is not None else None

    def get_registration_by_idempotency_key(
        self, event_id: str, idempotency_key: str
    ) -> Registration | None:
        row = self._conn.execute(
            """
            SELECT seq, id, event_id, attendee_name, email, tier,
                   status, idempotency_key, created_at
            FROM registrations
            WHERE event_id = ? AND idempotency_key = ?
            """,
            (event_id, idempotency_key),
        ).fetchone()
        return self._row_to_registration(row) if row is not None else None

    def get_active_registration_by_email(
        self, event_id: str, email: str
    ) -> Registration | None:
        normalised = email.strip().lower()
        statuses = tuple(status.value for status in ACTIVE_REGISTRATION_STATUSES)
        placeholders = ",".join("?" for _ in statuses)
        row = self._conn.execute(
            f"""
            SELECT seq, id, event_id, attendee_name, email, tier,
                   status, idempotency_key, created_at
            FROM registrations
            WHERE event_id = ? AND email = ? AND status IN ({placeholders})
            LIMIT 1
            """,
            (event_id, normalised, *statuses),
        ).fetchone()
        return self._row_to_registration(row) if row is not None else None

    def count_active_seats(self, event_id: str) -> int:
        statuses = tuple(status.value for status in SEAT_HOLDING_STATUSES)
        placeholders = ",".join("?" for _ in statuses)
        row = self._conn.execute(
            f"""
            SELECT COUNT(*) AS cnt
            FROM registrations
            WHERE event_id = ? AND status IN ({placeholders})
            """,
            (event_id, *statuses),
        ).fetchone()
        return int(row["cnt"]) if row is not None else 0

    def list_waitlisted_registrations(self, event_id: str) -> list[Registration]:
        rows = self._conn.execute(
            """
            SELECT seq, id, event_id, attendee_name, email, tier,
                   status, idempotency_key, created_at
            FROM registrations
            WHERE event_id = ? AND status = ?
            ORDER BY seq ASC
            """,
            (event_id, RegistrationStatus.WAITLISTED.value),
        ).fetchall()
        return [self._row_to_registration(row) for row in rows]
