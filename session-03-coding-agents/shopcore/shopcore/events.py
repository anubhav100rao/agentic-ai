"""Domain events and the transactional outbox.

State changes append an event to the Outbox; notifications/dispatcher.py delivers them
later (see docs/adr/0001-outbox-for-notifications.md).

IMPORTANT: every Event subclass must be listed in EVENT_TYPES. The outbox drops
unregistered events (with only a debug log line) so that ad-hoc test events never reach
customers. A new event that is not registered will silently never be delivered.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from itertools import count

from shopcore import clock
from shopcore.log import get_logger

log = get_logger(__name__)


@dataclass(frozen=True, kw_only=True)
class Event:
    occurred_at: datetime = field(default_factory=clock.now)

    @property
    def name(self) -> str:
        return type(self).__name__


@dataclass(frozen=True, kw_only=True)
class OrderPlaced(Event):
    order_id: str
    customer_id: str
    total_cents: int


@dataclass(frozen=True, kw_only=True)
class OrderPaid(Event):
    order_id: str
    customer_id: str
    payment_id: str


@dataclass(frozen=True, kw_only=True)
class PaymentFailed(Event):
    order_id: str
    customer_id: str
    reason: str


@dataclass(frozen=True, kw_only=True)
class OrderShipped(Event):
    order_id: str
    customer_id: str
    carrier: str
    tracking_number: str


@dataclass(frozen=True, kw_only=True)
class StockLow(Event):
    sku: str
    available: int


@dataclass(frozen=True, kw_only=True)
class HoldsExpired(Event):
    order_id: str
    skus: tuple[str, ...]


EVENT_TYPES: dict[str, type[Event]] = {
    cls.__name__: cls
    for cls in (OrderPlaced, OrderPaid, PaymentFailed, OrderShipped, StockLow, HoldsExpired)
}


@dataclass(frozen=True)
class OutboxEntry:
    id: int
    event: Event
    dispatched: bool = False


class Outbox:
    """In-memory outbox. storage/db.py persists entries for the CLI."""

    def __init__(self) -> None:
        self._entries: list[OutboxEntry] = []
        self._ids = count(1)

    def append(self, event: Event) -> OutboxEntry | None:
        if event.name not in EVENT_TYPES:
            log.debug("dropping unregistered event %s", event.name)
            return None
        entry = OutboxEntry(id=next(self._ids), event=event)
        self._entries.append(entry)
        return entry

    def pending(self) -> list[OutboxEntry]:
        return [e for e in self._entries if not e.dispatched]

    def all(self) -> list[OutboxEntry]:
        return list(self._entries)

    def mark_dispatched(self, entry_id: int) -> None:
        self._entries = [
            OutboxEntry(e.id, e.event, True) if e.id == entry_id else e for e in self._entries
        ]

    def of_type(self, event_type: type[Event]) -> list[Event]:
        return [e.event for e in self._entries if isinstance(e.event, event_type)]
