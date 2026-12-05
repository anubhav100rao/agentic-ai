"""Charging and refunding orders, with retries and idempotency."""
from __future__ import annotations

from shopcore.errors import GatewayTimeout, PaymentDeclined, ValidationError
from shopcore.log import get_logger
from shopcore.money import Money
from shopcore.orders import Order
from shopcore.payments.gateway import Charge, PaymentGateway, Refund

log = get_logger(__name__)


class PaymentService:
    def __init__(self, gateway: PaymentGateway, max_attempts: int = 3) -> None:
        self.gateway = gateway
        self.max_attempts = max_attempts

    def charge_order(self, order: Order, token: str) -> Charge:
        """Charge the order total. Safe to retry: the idempotency key is the order id."""
        if order.breakdown is None:
            raise ValidationError(f"order {order.id} has not been priced")
        key = f"order-{order.id}"
        for attempt in range(1, self.max_attempts + 1):
            try:
                return self.gateway.charge(order.breakdown.total, token, key)
            except GatewayTimeout:
                log.warning("charge timeout for %s (attempt %s)", order.id, attempt)
        raise PaymentDeclined(f"gateway unavailable after {self.max_attempts} attempts")

    def refund_order(self, order: Order, amount: Money | None = None) -> Refund:
        if order.payment_id is None or order.breakdown is None:
            raise ValidationError(f"order {order.id} was never paid")
        return self.gateway.refund(order.payment_id, amount or order.breakdown.total)
