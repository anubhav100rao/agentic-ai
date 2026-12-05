"""Sales tax / VAT.

Tax is calculated per line on the line's net (discounted) amount and rounded half-up
per line, because that is what our payment provider's invoices show. Shipping is not
taxed in any region we sell to today.
"""
from __future__ import annotations

from decimal import Decimal

from shopcore.errors import NotFound
from shopcore.money import Money, total
from shopcore.pricing.models import PricedLine

# region -> tax category -> percent
RATES: dict[str, dict[str, Decimal]] = {
    "CA": {"standard": Decimal("7.25"), "food": Decimal("0"), "digital": Decimal("0"), "exempt": Decimal("0")},
    "NY": {"standard": Decimal("8.875"), "food": Decimal("0"), "digital": Decimal("8.875"), "exempt": Decimal("0")},
    "TX": {"standard": Decimal("6.25"), "food": Decimal("0"), "digital": Decimal("6.25"), "exempt": Decimal("0")},
    "EU-DE": {"standard": Decimal("19"), "food": Decimal("7"), "digital": Decimal("19"), "exempt": Decimal("0")},
}


def rate_for(region: str, category: str) -> Decimal:
    try:
        return RATES[region][category]
    except KeyError:
        raise NotFound(f"no tax rate for region={region} category={category}") from None


def apply_tax(lines: list[PricedLine], region: str) -> Money:
    """Set line.tax on every line and return the total tax."""
    for line in lines:
        line.tax = line.net.percent(rate_for(region, line.tax_category))
    return total([line.tax for line in lines])
