from datetime import timedelta

import pytest

from shopcore import clock
from shopcore.errors import InsufficientStock, NotFound, ValidationError
from shopcore.inventory import Inventory


@pytest.fixture
def inv():
    return Inventory({"MUG-001": 10, "KET-100": 3}, hold_ttl_minutes=15)


def test_reserve_reduces_available_not_on_hand(inv):
    inv.reserve("ord-1", "MUG-001", 4)
    assert inv.on_hand("MUG-001") == 10
    assert inv.held("MUG-001") == 4
    assert inv.available("MUG-001") == 6


def test_cannot_reserve_more_than_available(inv):
    inv.reserve("ord-1", "KET-100", 2)
    with pytest.raises(InsufficientStock) as exc:
        inv.reserve("ord-2", "KET-100", 2)
    assert exc.value.available == 1


def test_commit_decrements_on_hand(inv):
    inv.reserve("ord-1", "MUG-001", 4)
    inv.commit("ord-1")
    assert inv.on_hand("MUG-001") == 6
    assert inv.held("MUG-001") == 0
    assert inv.holds_for("ord-1") == []


def test_release_drops_holds(inv):
    inv.reserve("ord-1", "MUG-001", 4)
    inv.reserve("ord-1", "KET-100", 1)
    assert inv.release("ord-1") == 2
    assert inv.available("MUG-001") == 10


def test_holds_expire_after_ttl(inv):
    inv.reserve("ord-1", "MUG-001", 4)
    clock.advance(timedelta(minutes=16))
    assert inv.available("MUG-001") == 10
    expired = inv.expire_holds()
    assert list(expired) == ["ord-1"]
    assert inv.holds_for("ord-1") == []


def test_commit_refuses_expired_holds(inv):
    inv.reserve("ord-1", "MUG-001", 1)
    clock.advance(timedelta(minutes=15))
    with pytest.raises(ValidationError):
        inv.commit("ord-1")


def test_restock(inv):
    inv.restock("KET-100", 5)
    assert inv.on_hand("KET-100") == 8


def test_untracked_sku(inv):
    assert not inv.tracks("EBOOK-01")
    with pytest.raises(NotFound):
        inv.on_hand("EBOOK-01")


def test_qty_must_be_positive(inv):
    with pytest.raises(ValidationError):
        inv.reserve("ord-1", "MUG-001", 0)
