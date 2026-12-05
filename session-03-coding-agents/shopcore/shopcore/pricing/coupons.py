"""Coupon codes entered at checkout."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from shopcore import clock
from shopcore.errors import CouponRejected
from shopcore.money import Money, total
from shopcore.pricing.models import Adjustment, PricedLine


class CouponKind(StrEnum):
    PERCENT = "percent"
    FIXED = "fixed"


@dataclass(frozen=True)
class Coupon:
    code: str
    kind: CouponKind
    value: Decimal  # percent for PERCENT, whole currency units for FIXED
    min_spend: Money
    # Marketing announces coupons as "valid through <date>". We store that date as
    # midnight UTC at the start of the day (see seed.py).
    expires_at: datetime
    exclusive: bool = False  # exclusive coupons switch off automatic promotions
    once_per_customer: bool = False

    def apply(self, lines: list[PricedLine]) -> Adjustment:
        label = f"Coupon {self.code}"
        if self.kind is CouponKind.PERCENT:
            applied = [line.add_discount(line.net.percent(self.value)) for line in lines]
            return Adjustment(label, total(applied))
        net_total = total([line.net for line in lines])
        amount = Money.of(self.value).min(net_total)
        shares = amount.allocate([line.net.cents for line in lines])
        applied = [line.add_discount(share) for line, share in zip(lines, shares)]
        return Adjustment(label, total(applied))


class CouponBook:
    def __init__(self, coupons: list[Coupon]) -> None:
        self._coupons = {c.code.upper(): c for c in coupons}
        self._redeemed: set[tuple[str, str]] = set()  # (code, customer_id)

    def lookup(self, code: str, customer_id: str) -> Coupon:
        """Find a usable coupon or raise CouponRejected. Does not check min_spend."""
        coupon = self._coupons.get(code.upper())
        if coupon is None:
            raise CouponRejected(code, "unknown")
        if clock.now() >= coupon.expires_at:
            raise CouponRejected(code, "expired")
        if coupon.once_per_customer and (coupon.code, customer_id) in self._redeemed:
            raise CouponRejected(code, "already_used")
        return coupon

    def check_min_spend(self, coupon: Coupon, merchandise: Money) -> None:
        if merchandise < coupon.min_spend:
            raise CouponRejected(coupon.code, "min_spend")

    def redeem(self, coupon: Coupon, customer_id: str) -> None:
        self._redeemed.add((coupon.code, customer_id))
