import pytest
from conftest import cart

from shopcore.errors import PaymentDeclined


def test_customer_gets_placed_and_paid_messages(app, asha):
    app.checkout.place_order(asha, cart("MUG-001"), "tok_visa")
    assert app.dispatcher.run_once() == 2
    subjects = [subject for _, subject, _ in app.sender.sent]
    assert subjects == ["We've received order ord-1001", "Order ord-1001 is confirmed"]
    assert all(to == "asha@example.com" for to, _, _ in app.sender.sent)


def test_events_without_templates_are_marked_dispatched(app, asha):
    app.checkout.place_order(asha, cart("KET-100"), "tok_visa")  # also emits StockLow
    assert app.dispatcher.run_once() == 2
    assert app.outbox.pending() == []
    assert app.dispatcher.run_once() == 0


def test_payment_failure_message(app, ben):
    with pytest.raises(PaymentDeclined):
        app.checkout.place_order(ben, cart("MUG-001"), "tok_decline")
    app.dispatcher.run_once()
    _, subject, body = app.sender.sent[-1]
    assert subject == "Problem with order ord-1001"
    assert "card declined" in body
