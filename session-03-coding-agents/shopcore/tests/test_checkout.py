import pytest
from conftest import cart

from shopcore.errors import CouponRejected, InsufficientStock, PaymentDeclined
from shopcore.events import OrderPaid, OrderPlaced, OrderShipped, PaymentFailed, StockLow
from shopcore.orders import Status


def event_names(app):
    return [entry.event.name for entry in app.outbox.all()]


def test_happy_path(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001:2", "EBOOK-01"), "tok_visa")
    assert order.status is Status.PAID
    assert order.payment_id is not None
    assert app.inventory.on_hand("MUG-001") == 38
    assert app.inventory.holds_for(order.id) == []
    assert event_names(app) == ["OrderPlaced", "OrderPaid"]
    paid = app.outbox.of_type(OrderPaid)[0]
    assert paid.payment_id == order.payment_id


def test_declined_card_cancels_and_releases_stock(app, asha):
    with pytest.raises(PaymentDeclined):
        app.checkout.place_order(asha, cart("KET-100:2"), "tok_decline")
    order = app.orders.list()[0]
    assert order.status is Status.CANCELLED
    assert app.inventory.available("KET-100") == 5
    assert app.inventory.on_hand("KET-100") == 5
    assert event_names(app) == ["OrderPlaced", "PaymentFailed"]
    assert app.outbox.of_type(PaymentFailed)[0].reason == "card declined"


def test_gateway_timeout_is_retried(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001"), "tok_flaky")
    assert order.status is Status.PAID
    assert app.gateway.attempts[f"order-{order.id}"] == 2


def test_out_of_stock_releases_earlier_holds(app, asha):
    with pytest.raises(InsufficientStock):
        app.checkout.place_order(asha, cart("MUG-001", "KET-100:6"), "tok_visa")
    assert app.inventory.available("MUG-001") == 40
    assert app.orders.list() == []
    assert app.outbox.all() == []


def test_coupon_is_redeemed_once(app, asha):
    app.checkout.place_order(asha, cart("KET-100"), "tok_visa", coupon_code="WELCOME10")
    with pytest.raises(CouponRejected):
        app.checkout.place_order(asha, cart("KET-100"), "tok_visa", coupon_code="WELCOME10")


def test_declined_payment_does_not_burn_the_coupon(app, asha):
    with pytest.raises(PaymentDeclined):
        app.checkout.place_order(asha, cart("KET-100"), "tok_decline", coupon_code="WELCOME10")
    order = app.checkout.place_order(asha, cart("KET-100"), "tok_visa", coupon_code="WELCOME10")
    assert order.coupon_code == "WELCOME10"


def test_low_stock_event(app, asha):
    app.checkout.place_order(asha, cart("KET-100"), "tok_visa")
    low = app.outbox.of_type(StockLow)
    assert [(e.sku, e.available) for e in low] == [("KET-100", 4)]


def test_order_total_matches_charge(app, ben):
    order = app.checkout.place_order(ben, cart("KET-100", "BOOK-01", "TSH-300"), "tok_visa")
    charge = app.gateway._charges[order.payment_id]
    assert charge.amount == order.breakdown.total


def test_ship(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001"), "tok_visa")
    app.checkout.ship(order.id, "UPS", "1Z999")
    assert order.status is Status.SHIPPED
    assert [s for s, _ in order.history] == [Status.PLACED, Status.PAID, Status.PACKED, Status.SHIPPED]
    assert app.outbox.of_type(OrderShipped)[0].tracking_number == "1Z999"


def test_order_placed_event_carries_total(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001"), "tok_visa")
    placed = app.outbox.of_type(OrderPlaced)[0]
    assert placed.total_cents == order.breakdown.total.cents
