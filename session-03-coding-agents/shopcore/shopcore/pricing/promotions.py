"""Automatic promotions (no code needed). Coupons live in coupons.py."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol

from shopcore import clock
from shopcore.money import Money, total
from shopcore.pricing.models import Adjustment, PricedLine


class Promotion(Protocol):
    id: str
    label: str
    starts_at: datetime
    ends_at: datetime

    def apply(self, lines: list[PricedLine]) -> Adjustment | None: ...


def is_active(promo: Promotion, at: datetime | None = None) -> bool:
    at = at or clock.now()
    return promo.starts_at <= at < promo.ends_at


@dataclass(frozen=True)
class PercentOffTag:
    """pct% off every line whose product carries tag."""

    id: str
    label: str
    tag: str
    pct: Decimal
    starts_at: datetime
    ends_at: datetime

    def apply(self, lines: list[PricedLine]) -> Adjustment | None:
        applied = [line.add_discount(line.net.percent(self.pct)) for line in lines if self.tag in line.tags]
        amount = total(applied)
        return Adjustment(self.label, amount) if amount.cents > 0 else None


@dataclass(frozen=True)
class ThresholdDiscount:
    """A fixed amount off once the (already discounted) merchandise reaches min_subtotal.

    The amount is spread across lines in proportion to their net value, so per-line tax
    stays correct.
    """

    id: str
    label: str
    min_subtotal: Money
    amount_off: Money
    starts_at: datetime
    ends_at: datetime

    def apply(self, lines: list[PricedLine]) -> Adjustment | None:
        subtotal = total([line.net for line in lines])
        if subtotal < self.min_subtotal or not lines:
            return None
        shares = self.amount_off.min(subtotal).allocate([line.net.cents for line in lines])
        applied = total([line.add_discount(share) for line, share in zip(lines, shares)])
        return Adjustment(self.label, applied)
