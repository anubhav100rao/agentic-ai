from dataclasses import dataclass

from shopcore.events import EVENT_TYPES, Event, OrderPaid, Outbox, StockLow


@dataclass(frozen=True, kw_only=True)
class NotRegistered(Event):
    note: str


def test_registered_events_are_stored():
    outbox = Outbox()
    entry = outbox.append(StockLow(sku="KET-100", available=2))
    assert entry is not None and entry.id == 1
    assert outbox.pending() == [entry]


def test_unregistered_events_are_dropped():
    outbox = Outbox()
    assert outbox.append(NotRegistered(note="hi")) is None
    assert outbox.all() == []


def test_mark_dispatched():
    outbox = Outbox()
    first = outbox.append(StockLow(sku="A", available=1))
    outbox.append(StockLow(sku="B", available=1))
    outbox.mark_dispatched(first.id)
    assert [e.event.sku for e in outbox.pending()] == ["B"]


def test_registry_uses_class_names():
    assert EVENT_TYPES["OrderPaid"] is OrderPaid


def test_events_are_stamped_with_clock(frozen_clock):
    assert StockLow(sku="A", available=1).occurred_at == frozen_clock
