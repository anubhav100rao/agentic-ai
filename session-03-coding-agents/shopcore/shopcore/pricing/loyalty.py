"""Loyalty discounts by customer tier.

Only applied when Settings.enable_loyalty is true (off by default).
"""
from __future__ import annotations

from decimal import Decimal

from shopcore.customers import Customer, Tier
from shopcore.money import total
from shopcore.pricing.models import Adjustment, PricedLine

TIER_PERCENT: dict[Tier, Decimal] = {
    Tier.STANDARD: Decimal("0"),
    Tier.SILVER: Decimal("2"),
    Tier.GOLD: Decimal("5"),
}


def apply_loyalty(lines: list[PricedLine], customer: Customer) -> Adjustment | None:
    pct = TIER_PERCENT[customer.tier]
    if pct == 0:
        return None
    applied = [line.add_discount(line.net.percent(pct)) for line in lines]
    return Adjustment(f"{customer.tier.value.title()} member discount", total(applied))
