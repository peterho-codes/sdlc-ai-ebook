"""Waitlist promotion strategies (Strategy pattern)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from waitlist_app.domain.models import AttendeeTier, Registration


# ANCHOR: promotion_strategy
class PromotionStrategy(Protocol):
    """Selects which waitlisted registration receives an opened seat."""

    def select_next(self, waitlisted: Sequence[Registration]) -> Registration | None:
        """Return the next registration to promote, or None if the waitlist is empty."""
        ...


class FifoPromotionStrategy:
    """Default v1 policy: promote the earliest waitlisted attendee first."""

    def select_next(self, waitlisted: Sequence[Registration]) -> Registration | None:
        if not waitlisted:
            return None
        return min(
            waitlisted,
            key=lambda reg: (
                reg.seq if reg.seq is not None else float("inf"),
                reg.created_at,
                reg.id,
            ),
        )
# ANCHOR_END: promotion_strategy


# ANCHOR: vip_promotion_strategy
class VipPriorityPromotionStrategy:
    """UC-5 policy: promote the earliest VIP waitlisted attendee, then fall back to STANDARD."""

    def select_next(self, waitlisted: Sequence[Registration]) -> Registration | None:
        if not waitlisted:
            return None
        return min(
            waitlisted,
            key=lambda reg: (
                0 if reg.tier == AttendeeTier.VIP else 1,
                reg.seq if reg.seq is not None else float("inf"),
                reg.created_at,
                reg.id,
            ),
        )
# ANCHOR_END: vip_promotion_strategy
