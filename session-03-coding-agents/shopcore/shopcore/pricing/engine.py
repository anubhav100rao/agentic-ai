"""PriceEngine: turns a cart into a PriceBreakdown.

Pipeline order (changing it changes prices, so it is covered by tests):
  1. automatic promotions (skipped entirely if the coupon is exclusive)
  2. coupon
  3. loyalty (only if Settings.enable_loyalty)
  4. shipping, on the discounted merchandise
  5. tax, per line, on each line's net amount
"""
from __future__ import annotations

from shopcore.catalog import Catalog
from shopcore.config import Settings
from shopcore.customers import Customer
from shopcore.log import get_logger
from shopcore.money import total
from shopcore.orders import OrderLine
from shopcore.pricing.coupons import CouponBook
from shopcore.pricing.loyalty import apply_loyalty
from shopcore.pricing.models import Adjustment, PriceBreakdown, PricedLine
from shopcore.pricing.promotions import Promotion, is_active
from shopcore.pricing.tax import apply_tax
from shopcore.shipping import quote_shipping

log = get_logger(__name__)


class PriceEngine:
    def __init__(
        self,
        catalog: Catalog,
        promotions: list[Promotion],
        coupons: CouponBook,
        settings: Settings,
    ) -> None:
        self.catalog = catalog
        self.promotions = promotions
        self.coupons = coupons
        self.settings = settings

    def quote(
        self,
        customer: Customer,
        order_lines: list[OrderLine],
        coupon_code: str | None = None,
        region: str | None = None,
    ) -> PriceBreakdown:
        region = region or customer.region
        lines = [self._priced_line(ol) for ol in order_lines]
        adjustments: list[Adjustment] = []

        coupon = self.coupons.lookup(coupon_code, customer.id) if coupon_code else None

        if not (coupon and coupon.exclusive):
            for promo in self.promotions:
                if is_active(promo):
                    adjustment = promo.apply(lines)
                    if adjustment:
                        adjustments.append(adjustment)

        if coupon:
            self.coupons.check_min_spend(coupon, total([line.net for line in lines]))
            adjustments.append(coupon.apply(lines))

        if self.settings.enable_loyalty:
            adjustment = apply_loyalty(lines, customer)
            if adjustment:
                adjustments.append(adjustment)

        shipping = quote_shipping(lines, region, self.settings.free_shipping_threshold)
        tax_total = apply_tax(lines, region)
        merchandise = total([line.net for line in lines])
        log.debug("quoted %s for %s", merchandise, customer.id)
        return PriceBreakdown(
            lines=tuple(lines),
            adjustments=tuple(adjustments),
            merchandise_total=merchandise,
            shipping=shipping,
            tax_total=tax_total,
            coupon_code=coupon.code if coupon else None,
        )

    def _priced_line(self, order_line: OrderLine) -> PricedLine:
        product = self.catalog.get(order_line.sku)
        return PricedLine(
            sku=product.sku,
            name=product.name,
            qty=order_line.qty,
            unit_price=product.price,
            tax_category=product.tax_category,
            digital=product.digital,
            weight_g=product.weight_g,
            tags=product.tags,
        )
