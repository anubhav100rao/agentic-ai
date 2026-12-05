from decimal import Decimal

from pantry.report import stock_value
from pantry.store import load_items


def test_stock_value():
    assert stock_value(load_items()) == Decimal("364.50")
