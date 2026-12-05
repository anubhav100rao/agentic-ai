import pytest
from conftest import cart

from shopcore.errors import NotFound
from shopcore.money import Money
from shopcore.pricing.tax import rate_for


def test_tax_is_rounded_per_line_not_on_order_total(app, asha):
    # 7.25% of 14.00 = 1.015 -> 1.02 and of 11.00 = 0.7975 -> 0.80, so 1.82.
    # On the order total it would be 7.25% of 25.00 = 1.8125 -> 1.81.
    b = app.engine.quote(asha, cart("MUG-001", "CAN-700"))
    assert [line.tax for line in b.lines] == [Money(102), Money(80)]
    assert b.tax_total == Money(182)


def test_reduced_food_rate_in_germany(app, dana):
    b = app.engine.quote(dana, cart("HON-020"))
    assert b.tax_total == Money(94)


def test_digital_goods_taxed_in_new_york(app, ben):
    b = app.engine.quote(ben, cart("EBOOK-01"))
    assert b.tax_total == Money(133)


def test_gift_cards_are_exempt_everywhere(app, ben, dana):
    assert app.engine.quote(ben, cart("GIFT-25")).tax_total == Money(0)
    assert app.engine.quote(dana, cart("GIFT-25")).tax_total == Money(0)


def test_unknown_rate():
    with pytest.raises(NotFound):
        rate_for("FR", "standard")
