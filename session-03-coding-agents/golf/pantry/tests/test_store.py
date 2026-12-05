import pytest

from pantry.store import UnknownItem, find, load_items


def test_load_items():
    items = load_items()
    assert len(items) == 12
    assert items[0].sku == "BEAN-ESP"


def test_find():
    items = load_items()
    assert find(items, "OAT-1L").name == "Oat milk"
    with pytest.raises(UnknownItem):
        find(items, "NOPE")
