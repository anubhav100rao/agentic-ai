"""Shipping rates by zone and parcel weight."""
from __future__ import annotations

from shopcore.errors import NotFound
from shopcore.money import Money
from shopcore.pricing.models import PricedLine

REGION_ZONE: dict[str, int] = {"CA": 1, "NY": 2, "TX": 2, "EU-DE": 3}

# zone -> list of (max grams inclusive, price); None means "anything heavier"
RATE_TABLE: dict[int, list[tuple[int | None, Money]]] = {
    1: [(500, Money(495)), (2000, Money(795)), (None, Money(1295))],
    2: [(500, Money(595)), (2000, Money(995)), (None, Money(1495))],
    3: [(500, Money(1400)), (2000, Money(2200)), (None, Money(3500))],
}

# Free shipping is a domestic-only offer.
FREE_SHIPPING_ZONES = {1, 2}


def zone_for(region: str) -> int:
    try:
        return REGION_ZONE[region]
    except KeyError:
        raise NotFound(f"we do not ship to {region}") from None


def parcel_weight(lines: list[PricedLine]) -> int:
    return sum(line.weight_g * line.qty for line in lines if not line.digital)


def quote_shipping(lines: list[PricedLine], region: str, free_threshold: Money) -> Money:
    """Shipping for an order whose discounts have already been applied."""
    if all(line.digital for line in lines):
        return Money.zero()
    zone = zone_for(region)
    merchandise = Money.zero()
    for line in lines:
        merchandise = merchandise + line.net
    if zone in FREE_SHIPPING_ZONES and merchandise >= free_threshold:
        return Money.zero()
    weight = parcel_weight(lines)
    for max_grams, price in RATE_TABLE[zone]:
        if max_grams is None or weight <= max_grams:
            return price
    raise NotFound(f"no rate for {weight}g in zone {zone}")
