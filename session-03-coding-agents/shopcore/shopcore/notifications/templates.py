"""Customer-facing message templates, keyed by event name.

Events without a template here are marked dispatched without sending anything
(StockLow, for example, is for the ops dashboard, not customers).
"""
from __future__ import annotations

TEMPLATES: dict[str, tuple[str, str]] = {
    "OrderPlaced": (
        "We've received order {order_id}",
        "Hi {name}, thanks for your order {order_id}. We'll email you again once payment clears.",
    ),
    "OrderPaid": (
        "Order {order_id} is confirmed",
        "Hi {name}, payment for order {order_id} went through. We're packing it now.",
    ),
    "PaymentFailed": (
        "Problem with order {order_id}",
        "Hi {name}, we couldn't take payment for order {order_id} ({reason}). Nothing was charged.",
    ),
    "OrderShipped": (
        "Order {order_id} is on its way",
        "Hi {name}, {carrier} is delivering order {order_id}. Tracking number: {tracking_number}.",
    ),
}
