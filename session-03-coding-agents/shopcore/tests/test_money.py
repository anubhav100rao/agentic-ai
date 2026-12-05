from decimal import Decimal

import pytest

from shopcore.errors import CurrencyMismatch, ValidationError
from shopcore.money import Money, total


def test_of_parses_decimal_strings():
    assert Money.of("12.99") == Money(1299)
    assert Money.of("0.005") == Money(1)  # half-up
    assert Money.of(3) == Money(300)


def test_of_rejects_floats():
    with pytest.raises(ValidationError):
        Money.of(12.99)  # noqa: house rules allow floats in tests


def test_cents_must_be_int():
    with pytest.raises(ValidationError):
        Money(Decimal("1.5"))


def test_arithmetic_and_ordering():
    assert Money(500) + Money(250) == Money(750)
    assert Money(500) - Money(750) == Money(-250)
    assert Money(199) * 3 == Money(597)
    assert 2 * Money(199) == Money(398)
    assert Money(100) < Money(101)
    assert Money(100).min(Money(50)) == Money(50)


def test_currency_mismatch():
    with pytest.raises(CurrencyMismatch):
        Money(100, "USD") + Money(100, "EUR")


def test_percent_rounds_half_up():
    assert Money(1000).percent(Decimal("7.25")) == Money(73)  # 72.5 -> 73
    assert Money(1900).percent(15) == Money(285)
    assert Money(999).percent("8.875") == Money(89)  # 88.66


def test_allocate_never_loses_a_cent():
    parts = Money(100).allocate([1, 1, 1])
    assert parts == [Money(34), Money(33), Money(33)]
    assert total(Money(1000).allocate([1900, 1400, 725])) == Money(1000)


def test_allocate_zero_weights():
    assert Money(100).allocate([0, 0]) == [Money(0), Money(0)]


def test_str():
    assert str(Money(1299)) == "$12.99"
    assert str(Money(-5)) == "-$0.05"
