from __future__ import annotations

from decimal import Decimal

from pantry.models import Item


def stock_value(items: list[Item]) -> Decimal:
    return sum((item.unit_cost * item.on_hand for item in items), Decimal("0"))


def format_item(item: Item) -> str:
    return f"{item.sku}\t{item.name}\t{item.on_hand} {item.unit}\t{item.supplier}"
