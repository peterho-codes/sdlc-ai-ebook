"""Composition root / factory wiring adapters from environment variables (Factory pattern)."""

from __future__ import annotations

import os

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.adapters.notifications import (
    AdapterNotificationObserver,
    ConsoleNotificationAdapter,
)
from waitlist_app.adapters.postgres_repo import PostgresEventRepository
from waitlist_app.adapters.sqlite_repo import SQLiteEventRepository
from waitlist_app.domain.strategies import FifoPromotionStrategy
from waitlist_app.ports.repositories import EventRepository
from waitlist_app.services.waitlist_service import WaitlistService


def create_repository() -> EventRepository:
    """Select the configured persistence adapter."""
    backend = os.getenv("STORAGE_BACKEND", "memory").strip().lower()
    if backend == "memory":
        return InMemoryEventRepository()
    if backend == "sqlite":
        return SQLiteEventRepository(os.getenv("SQLITE_PATH", "waitlist.sqlite3"))
    if backend == "postgres":
        return PostgresEventRepository(os.getenv("DATABASE_URL", ""))
    raise ValueError(
        f"Unsupported STORAGE_BACKEND '{backend}'. Expected 'memory', 'sqlite', or 'postgres'."
    )


def create_waitlist_service() -> WaitlistService:
    """Construct a fully wired WaitlistService."""
    repository = create_repository()
    strategy = FifoPromotionStrategy()
    observer = AdapterNotificationObserver(ConsoleNotificationAdapter())
    return WaitlistService(
        repository=repository,
        promotion_strategy=strategy,
        observers=[observer],
    )
