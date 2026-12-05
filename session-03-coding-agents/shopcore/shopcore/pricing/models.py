"""Value objects shared by the pricing modules."""
from __future__ import annotations

from dataclasses import dataclass, field

from shopcore.money import Money, total


@dataclass
class PricedLine:
    """One cart line while it moves through the pricing pipeline (mutable on purpose)."""

    sku: str
    name: str
    qty: int
    unit_price: Money
    tax_category: str
    digital: bool
    weight_g: int
    tags: frozenset[str] = field(default_factory=frozenset)
    discount: Money = field(default_factory=Money.zero)
    tax: Money = field(default_factory=Money.zero)

    @property
    def gross(self) -> Money:
        return self.unit_price * self.qty

    @property
    def net(self) -> Money:
        """Gross minus discounts, never below zero."""
        value = self.gross - self.discount
        return value if value.cents > 0 else Money.zero(value.currency)

    def add_discount(self, amount: Money) -> Money:
        """Apply up to amount of discount; returns what was actually applied."""
        applied = amount.min(self.net)
        self.discount = self.discount + applied
        return applied


@dataclass(frozen=True)
class Adjustment:
    label: str
    amount: Money  # positive number = money taken off


@dataclass(frozen=True)
class PriceBreakdown:
    lines: tuple[PricedLine, ...]
    adjustments: tuple[Adjustment, ...]
    merchandise_total: Money
    shipping: Money
    tax_total: Money
    coupon_code: str | None = None

    @property
    def discount_total(self) -> Money:
        return total([a.amount for a in self.adjustments])

    @property
    def total(self) -> Money:
        return self.merchandise_total + self.shipping + self.tax_total
