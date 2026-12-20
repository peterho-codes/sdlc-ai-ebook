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
from waitlist_app.adapters.webhook import WebhookNotificationAdapter
from waitlist_app.domain.strategies import (
    FifoPromotionStrategy,
    PromotionStrategy,
    VipPriorityPromotionStrategy,
)
from waitlist_app.ports.notifications import NotificationObserver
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


def create_promotion_strategy() -> PromotionStrategy:
    """Select the configured waitlist promotion strategy (UC-5)."""
    policy = os.getenv("PROMOTION_STRATEGY", "fifo").strip().lower()
    if policy == "fifo":
        return FifoPromotionStrategy()
    if policy == "vip":
        return VipPriorityPromotionStrategy()
    raise ValueError(
        f"Unsupported PROMOTION_STRATEGY '{policy}'. Expected 'fifo' or 'vip'."
    )


def create_observers() -> list[NotificationObserver]:
    """Build notification observers from environment configuration (UC-6)."""
    observers: list[NotificationObserver] = [
        AdapterNotificationObserver(ConsoleNotificationAdapter())
    ]
    webhook_url = os.getenv("WEBHOOK_URL", "").strip()
    if webhook_url:
        webhook_secret = os.getenv("WEBHOOK_SECRET", "")
        webhook_timeout = float(os.getenv("WEBHOOK_TIMEOUT_SECONDS", "3.0"))
        observers.append(
            AdapterNotificationObserver(
                WebhookNotificationAdapter(
                    url=webhook_url,
                    secret=webhook_secret,
                    timeout_seconds=webhook_timeout,
                )
            )
        )
    return observers


def create_waitlist_service() -> WaitlistService:
    """Construct a fully wired WaitlistService."""
    repository = create_repository()
    strategy = create_promotion_strategy()
    observers = create_observers()
    return WaitlistService(
        repository=repository,
        promotion_strategy=strategy,
        observers=observers,
    )
