from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Item:
    sku: str
    name: str
    unit: str
    on_hand: int
    reorder_level: int
    unit_cost: Decimal
    supplier: str
