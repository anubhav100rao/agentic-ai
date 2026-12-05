"""Pricing v1 (2023). Superseded by shopcore.pricing in v2.0.

Kept for reference while finance reconciles old invoices. Not imported anywhere.
"""

TAX = {"CA": 0.0725, "NY": 0.08875, "TX": 0.0625}
COUPONS = {"WELCOME10": 0.10, "FLAT5": 5.0}


def price_cart(items, region="CA", coupon=None):
    """items: list of (price, qty). Returns the total in dollars (float)."""
    subtotal = sum(price * qty for price, qty in items)
    tax = subtotal * TAX.get(region, 0.0)
    discount = 0.0
    if coupon in COUPONS:
        value = COUPONS[coupon]
        discount = subtotal * value if value < 1 else value
    shipping = 0.0 if subtotal >= 50 else 4.95
    return round(subtotal + tax - discount + shipping, 2)
