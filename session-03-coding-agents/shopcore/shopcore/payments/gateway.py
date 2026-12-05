"""Payment gateway interface and a deterministic fake for development and tests.

Fake card tokens:
  tok_visa     always succeeds
  tok_decline  always declined
  tok_flaky    first charge attempt times out, retries succeed
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import count
from typing import Protocol

from shopcore.errors import GatewayTimeout, NotFound, PaymentDeclined
from shopcore.money import Money


@dataclass(frozen=True)
class Charge:
    id: str
    amount: Money
    token: str
    idempotency_key: str


@dataclass(frozen=True)
class Refund:
    id: str
    charge_id: str
    amount: Money


class PaymentGateway(Protocol):
    def charge(self, amount: Money, token: str, idempotency_key: str) -> Charge: ...

    def refund(self, charge_id: str, amount: Money) -> Refund: ...


class FakeGateway:
    def __init__(self) -> None:
        self._charges: dict[str, Charge] = {}
        self._by_key: dict[str, Charge] = {}
        self.refunds: list[Refund] = []
        self.attempts: dict[str, int] = {}
        self._ids = count(1)

    def charge(self, amount: Money, token: str, idempotency_key: str) -> Charge:
        self.attempts[idempotency_key] = self.attempts.get(idempotency_key, 0) + 1
        if idempotency_key in self._by_key:
            return self._by_key[idempotency_key]
        if token == "tok_decline":
            raise PaymentDeclined("card declined")
        if token == "tok_flaky" and self.attempts[idempotency_key] == 1:
            raise GatewayTimeout("gateway timed out")
        charge = Charge(f"ch_{next(self._ids):04d}", amount, token, idempotency_key)
        self._charges[charge.id] = charge
        self._by_key[idempotency_key] = charge
        return charge

    def refund(self, charge_id: str, amount: Money) -> Refund:
        charge = self._charges.get(charge_id)
        if charge is None:
            raise NotFound(f"no charge {charge_id}")
        already = sum(r.amount.cents for r in self.refunds if r.charge_id == charge_id)
        if already + amount.cents > charge.amount.cents:
            raise PaymentDeclined("refund exceeds charge")
        refund = Refund(f"re_{next(self._ids):04d}", charge_id, amount)
        self.refunds.append(refund)
        return refund
