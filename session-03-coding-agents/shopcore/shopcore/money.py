"""Money as integer minor units (cents).

Never use floats for money in this codebase. See docs/adr/0003-money-as-integer-cents.md.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import total_ordering

from shopcore.errors import CurrencyMismatch, ValidationError

DEFAULT_CURRENCY = "USD"


@total_ordering
@dataclass(frozen=True)
class Money:
    cents: int
    currency: str = DEFAULT_CURRENCY

    def __post_init__(self) -> None:
        if isinstance(self.cents, bool) or not isinstance(self.cents, int):
            raise ValidationError(f"Money.cents must be int, got {type(self.cents).__name__}")

    # -- construction -------------------------------------------------------
    @classmethod
    def of(cls, amount: str | int | Decimal, currency: str = DEFAULT_CURRENCY) -> Money:
        """Build from a decimal amount: Money.of("12.99") == Money(1299).

        Strings and Decimals only (ints are whole units). Floats are rejected on purpose.
        """
        if isinstance(amount, bool) or not isinstance(amount, (str, int, Decimal)):
            raise ValidationError(f"Money.of() does not accept {type(amount).__name__}")
        cents = (Decimal(amount) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        return cls(int(cents), currency)

    @classmethod
    def zero(cls, currency: str = DEFAULT_CURRENCY) -> Money:
        return cls(0, currency)

    # -- arithmetic ---------------------------------------------------------
    def _check(self, other: Money) -> None:
        if not isinstance(other, Money):
            raise ValidationError(f"cannot combine Money with {type(other).__name__}")
        if other.currency != self.currency:
            raise CurrencyMismatch(f"{self.currency} vs {other.currency}")

    def __add__(self, other: Money) -> Money:
        self._check(other)
        return Money(self.cents + other.cents, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._check(other)
        return Money(self.cents - other.cents, self.currency)

    def __neg__(self) -> Money:
        return Money(-self.cents, self.currency)

    def __mul__(self, qty: int) -> Money:
        if isinstance(qty, bool) or not isinstance(qty, int):
            raise ValidationError("Money can only be multiplied by an int quantity")
        return Money(self.cents * qty, self.currency)

    __rmul__ = __mul__

    def __lt__(self, other: Money) -> bool:
        self._check(other)
        return self.cents < other.cents

    def percent(self, pct: Decimal | int | str) -> Money:
        """pct percent of this amount, rounded half-up to the cent."""
        raw = Decimal(self.cents) * Decimal(pct) / Decimal(100)
        return Money(int(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP)), self.currency)

    def allocate(self, weights: list[int]) -> list[Money]:
        """Split this amount across weights without losing or inventing a cent.

        Uses largest-remainder: Money(100).allocate([1, 1, 1]) -> [34, 33, 33].
        """
        if not weights or any(w < 0 for w in weights):
            raise ValidationError("weights must be non-empty and non-negative")
        total_weight = sum(weights)
        if total_weight == 0:
            return [Money.zero(self.currency) for _ in weights]
        shares = [self.cents * w // total_weight for w in weights]
        remainders = [self.cents * w % total_weight for w in weights]
        leftover = self.cents - sum(shares)
        order = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
        for i in order[:leftover]:
            shares[i] += 1
        return [Money(s, self.currency) for s in shares]

    def min(self, other: Money) -> Money:
        return self if self <= other else other

    def is_zero(self) -> bool:
        return self.cents == 0

    def __str__(self) -> str:
        sign = "-" if self.cents < 0 else ""
        whole, frac = divmod(abs(self.cents), 100)
        return f"{sign}${whole}.{frac:02d}"


def total(amounts: list[Money], currency: str = DEFAULT_CURRENCY) -> Money:
    result = Money.zero(currency)
    for amount in amounts:
        result = result + amount
    return result
