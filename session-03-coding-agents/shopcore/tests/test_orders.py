from datetime import timedelta

import pytest

from shopcore import clock
from shopcore.errors import InvalidTransition, NotFound
from shopcore.orders import InMemoryOrderRepository, Order, OrderLine, Status


def make_order() -> Order:
    return Order(id="ord-1", customer_id="c-001", lines=[OrderLine("MUG-001", 1)], region="CA")


def test_happy_path_and_history(frozen_clock):
    order = make_order()
    order.transition(Status.PLACED)
    clock.advance(timedelta(minutes=2))
    order.transition(Status.PAID)
    assert order.status is Status.PAID
    assert order.entered_at(Status.PLACED) == frozen_clock
    assert order.entered_at(Status.PAID) == frozen_clock + timedelta(minutes=2)
    assert order.entered_at(Status.SHIPPED) is None


@pytest.mark.parametrize(
    "path",
    [
        [Status.PLACED, Status.PAID, Status.CANCELLED],
        [Status.SHIPPED],
        [Status.PLACED, Status.PAID, Status.PACKED, Status.REFUNDED],
    ],
)
def test_illegal_transitions(path):
    order = make_order()
    with pytest.raises(InvalidTransition):
        for status in path:
            order.transition(status)


def test_terminal_states():
    order = make_order()
    order.transition(Status.CANCELLED)
    with pytest.raises(InvalidTransition):
        order.transition(Status.PLACED)


def test_repository():
    repo = InMemoryOrderRepository()
    order = make_order()
    repo.save(order)
    assert repo.get("ord-1") is order
    assert repo.next_id() == "ord-1001"
    with pytest.raises(NotFound):
        repo.get("ord-404")
