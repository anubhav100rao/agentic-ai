from conftest import cart

from shopcore.storage.db import Database, OrderLog


def test_migrations_apply_once():
    db = Database(":memory:")
    assert db.migrate() == ["001_orders.sql", "002_order_customer_index.sql"]
    assert db.migrate() == []


def test_order_log_roundtrip(app, asha):
    order = app.checkout.place_order(asha, cart("MUG-001"), "tok_visa")
    db = Database(":memory:")
    db.migrate()
    log = OrderLog(db)
    log.record(order)
    rows = log.list()
    assert [(r.id, r.status, r.total_cents) for r in rows] == [(order.id, "paid", order.breakdown.total.cents)]
