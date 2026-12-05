"""Stock levels and reservations. Digital products are never tracked here."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import count

from shopcore import clock
from shopcore.errors import InsufficientStock, NotFound, ValidationError
from shopcore.log import get_logger

log = get_logger(__name__)


@dataclass(frozen=True)
class Hold:
    id: int
    order_id: str
    sku: str
    qty: int
    expires_at: datetime

    def active(self, at: datetime) -> bool:
        return at < self.expires_at


class Inventory:
    def __init__(self, on_hand: dict[str, int], hold_ttl_minutes: int = 15) -> None:
        self._on_hand = dict(on_hand)
        self._holds: list[Hold] = []
        self._ids = count(1)
        self._ttl = timedelta(minutes=hold_ttl_minutes)

    # -- queries ------------------------------------------------------------
    def tracks(self, sku: str) -> bool:
        return sku in self._on_hand

    def on_hand(self, sku: str) -> int:
        self._require(sku)
        return self._on_hand[sku]

    def held(self, sku: str) -> int:
        at = clock.now()
        return sum(h.qty for h in self._holds if h.sku == sku and h.active(at))

    def available(self, sku: str) -> int:
        return self.on_hand(sku) - self.held(sku)

    def holds_for(self, order_id: str) -> list[Hold]:
        return [h for h in self._holds if h.order_id == order_id]

    def skus(self) -> list[str]:
        return sorted(self._on_hand)

    # -- commands -----------------------------------------------------------
    def reserve(self, order_id: str, sku: str, qty: int) -> Hold:
        """Reserve stock for an order."""
        if qty < 1:
            raise ValidationError("qty must be at least 1")
        available = self.available(sku)
        if qty > available:
            raise InsufficientStock(sku, qty, available)
        hold = Hold(next(self._ids), order_id, sku, qty, clock.now() + self._ttl)
        self._holds.append(hold)
        log.info("hold %s: %s x%s for %s", hold.id, sku, qty, order_id)
        return hold

    def commit(self, order_id: str) -> None:
        """Convert an order's active holds into stock decrements."""
        at = clock.now()
        holds = self.holds_for(order_id)
        expired = [h for h in holds if not h.active(at)]
        if expired:
            raise ValidationError(f"order {order_id} has expired holds; re-reserve first")
        for hold in holds:
            self._on_hand[hold.sku] -= hold.qty
        self._holds = [h for h in self._holds if h.order_id != order_id]

    def release(self, order_id: str) -> int:
        """Drop an order's holds. Returns the number of holds released."""
        before = len(self._holds)
        self._holds = [h for h in self._holds if h.order_id != order_id]
        return before - len(self._holds)

    def restock(self, sku: str, qty: int) -> None:
        self._require(sku)
        if qty < 1:
            raise ValidationError("qty must be at least 1")
        self._on_hand[sku] += qty

    def expire_holds(self) -> dict[str, list[Hold]]:
        """Remove expired holds; returns them grouped by order id."""
        at = clock.now()
        expired: dict[str, list[Hold]] = {}
        for hold in self._holds:
            if not hold.active(at):
                expired.setdefault(hold.order_id, []).append(hold)
        self._holds = [h for h in self._holds if h.active(at)]
        return expired

    def _require(self, sku: str) -> None:
        if sku not in self._on_hand:
            raise NotFound(f"inventory does not track {sku}")
