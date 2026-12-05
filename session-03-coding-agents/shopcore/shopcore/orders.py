"""The Order aggregate and its state machine."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from shopcore import clock
from shopcore.errors import InvalidTransition, NotFound
from shopcore.pricing.models import PriceBreakdown


class Status(StrEnum):
    DRAFT = "draft"
    PLACED = "placed"
    PAID = "paid"
    PACKED = "packed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


# Allowed moves. Anything not listed raises InvalidTransition.
TRANSITIONS: dict[Status, frozenset[Status]] = {
    Status.DRAFT: frozenset({Status.PLACED, Status.CANCELLED}),
    Status.PLACED: frozenset({Status.PAID, Status.CANCELLED}),
    Status.PAID: frozenset({Status.PACKED, Status.REFUNDED}),
    Status.PACKED: frozenset({Status.SHIPPED}),
    Status.SHIPPED: frozenset({Status.DELIVERED}),
    Status.DELIVERED: frozenset({Status.REFUNDED}),
    Status.CANCELLED: frozenset(),
    Status.REFUNDED: frozenset(),
}


@dataclass(frozen=True)
class OrderLine:
    sku: str
    qty: int


@dataclass
class Order:
    id: str
    customer_id: str
    lines: list[OrderLine]
    region: str
    status: Status = Status.DRAFT
    breakdown: PriceBreakdown | None = None
    coupon_code: str | None = None
    payment_id: str | None = None
    created_at: datetime = field(default_factory=clock.now)
    history: list[tuple[Status, datetime]] = field(default_factory=list)

    def transition(self, to: Status) -> None:
        if to not in TRANSITIONS[self.status]:
            raise InvalidTransition(f"order {self.id}: {self.status} -> {to} not allowed")
        self.status = to
        self.history.append((to, clock.now()))

    def entered_at(self, status: Status) -> datetime | None:
        """When the order last entered status, or None if it never did."""
        for recorded, at in reversed(self.history):
            if recorded == status:
                return at
        return None


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._seq = 1000

    def next_id(self) -> str:
        self._seq += 1
        return f"ord-{self._seq}"

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def get(self, order_id: str) -> Order:
        try:
            return self._orders[order_id]
        except KeyError:
            raise NotFound(f"no order {order_id}") from None

    def list(self) -> list[Order]:
        return list(self._orders.values())
