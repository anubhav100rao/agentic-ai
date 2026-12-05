"""CheckoutService: the one place that coordinates pricing, stock, payment and events."""
from __future__ import annotations

from dataclasses import dataclass

from shopcore.catalog import Catalog
from shopcore.config import Settings
from shopcore.customers import Customer
from shopcore.errors import PaymentDeclined, ShopError
from shopcore.events import OrderPaid, OrderPlaced, OrderShipped, Outbox, PaymentFailed, StockLow
from shopcore.inventory import Inventory
from shopcore.log import get_logger
from shopcore.orders import InMemoryOrderRepository, Order, OrderLine, Status
from shopcore.payments.service import PaymentService
from shopcore.pricing.engine import PriceEngine

log = get_logger(__name__)


@dataclass
class CheckoutService:
    catalog: Catalog
    inventory: Inventory
    engine: PriceEngine
    payments: PaymentService
    outbox: Outbox
    orders: InMemoryOrderRepository
    settings: Settings

    def place_order(
        self,
        customer: Customer,
        lines: list[OrderLine],
        payment_token: str,
        coupon_code: str | None = None,
    ) -> Order:
        """Price, reserve, charge. On any failure, holds are released."""
        breakdown = self.engine.quote(customer, lines, coupon_code)
        order = Order(
            id=self.orders.next_id(),
            customer_id=customer.id,
            lines=list(lines),
            region=customer.region,
            breakdown=breakdown,
            coupon_code=breakdown.coupon_code,
        )

        try:
            for line in lines:
                if self.inventory.tracks(line.sku):
                    self.inventory.reserve(order.id, line.sku, line.qty)
        except ShopError:
            self.inventory.release(order.id)
            raise

        order.transition(Status.PLACED)
        self.orders.save(order)
        self.outbox.append(
            OrderPlaced(order_id=order.id, customer_id=customer.id, total_cents=breakdown.total.cents)
        )

        try:
            charge = self.payments.charge_order(order, payment_token)
        except PaymentDeclined as exc:
            self.inventory.release(order.id)
            order.transition(Status.CANCELLED)
            self.outbox.append(PaymentFailed(order_id=order.id, customer_id=customer.id, reason=str(exc)))
            log.info("order %s cancelled: %s", order.id, exc)
            raise

        self.inventory.commit(order.id)
        order.payment_id = charge.id
        order.transition(Status.PAID)
        self.outbox.append(OrderPaid(order_id=order.id, customer_id=customer.id, payment_id=charge.id))

        if order.coupon_code:
            self.engine.coupons.redeem(self.engine.coupons.lookup(order.coupon_code, customer.id), customer.id)

        self._check_low_stock(order)
        return order

    def ship(self, order_id: str, carrier: str, tracking_number: str) -> Order:
        order = self.orders.get(order_id)
        if order.status is Status.PAID:
            order.transition(Status.PACKED)
        order.transition(Status.SHIPPED)
        self.outbox.append(
            OrderShipped(
                order_id=order.id,
                customer_id=order.customer_id,
                carrier=carrier,
                tracking_number=tracking_number,
            )
        )
        return order

    def _check_low_stock(self, order: Order) -> None:
        for line in order.lines:
            if not self.inventory.tracks(line.sku):
                continue
            available = self.inventory.available(line.sku)
            if available < self.settings.low_stock_threshold:
                self.outbox.append(StockLow(sku=line.sku, available=available))
