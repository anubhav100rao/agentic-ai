import pytest
from conftest import cart

from shopcore.errors import PaymentDeclined, ValidationError
from shopcore.money import Money
from shopcore.orders import Order, OrderLine
from shopcore.payments.gateway import FakeGateway


def test_same_idempotency_key_returns_same_charge():
    gw = FakeGateway()
    first = gw.charge(Money(500), "tok_visa", "k1")
    second = gw.charge(Money(500), "tok_visa", "k1")
    assert first == second
    assert gw.attempts["k1"] == 2


def test_refund_full_and_too_much(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001"), "tok_visa")
    refund = app.payments.refund_order(order)
    assert refund.amount == order.breakdown.total
    with pytest.raises(PaymentDeclined):
        app.payments.refund_order(order, Money(1))


def test_cannot_charge_unpriced_order(app):
    order = Order(id="ord-x", customer_id="c-001", lines=[OrderLine("MUG-001", 1)], region="CA")
    with pytest.raises(ValidationError):
        app.payments.charge_order(order, "tok_visa")


def test_cannot_refund_unpaid_order(app):
    order = Order(id="ord-x", customer_id="c-001", lines=[OrderLine("MUG-001", 1)], region="CA")
    with pytest.raises(ValidationError):
        app.payments.refund_order(order)
