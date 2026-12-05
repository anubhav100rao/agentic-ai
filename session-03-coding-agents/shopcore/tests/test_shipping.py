import pytest
from conftest import cart

from shopcore.errors import NotFound
from shopcore.money import Money


def test_digital_only_orders_ship_free(app, ben):
    assert app.engine.quote(ben, cart("EBOOK-01", "GIFT-10")).shipping == Money(0)


def test_weight_bracket(app, ben):
    assert app.engine.quote(ben, cart("BAG-200")).shipping == Money(595)  # 250g, zone 2


def test_free_shipping_over_threshold(app, asha):
    assert app.engine.quote(asha, cart("KET-100")).shipping == Money(0)


def test_free_shipping_is_domestic_only(app, dana):
    assert app.engine.quote(dana, cart("KET-100")).shipping == Money(2200)  # 1100g, zone 3


def test_heavy_parcel(app, dana):
    assert app.engine.quote(dana, cart("BOOK-01:2", "TSH-300:5")).shipping == Money(3500)  # 2200g, zone 3


def test_free_shipping_after_discounts(app, asha):
    # 53.25 gross, 52.16 after the tea promotion, 47.16 after FLAT5: shipping is charged.
    b = app.engine.quote(asha, cart("BOOK-01", "BAG-200", "INF-050"), coupon_code="FLAT5")
    assert b.shipping == Money(795)


def test_unknown_region(app, asha):
    with pytest.raises(NotFound):
        app.engine.quote(asha, cart("MUG-001"), region="FR")
