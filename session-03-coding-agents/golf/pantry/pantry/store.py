from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from pantry.log import get_logger
from pantry.models import Item

log = get_logger(__name__)
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "pantry.json"


class UnknownItem(LookupError):
    pass


def load_items(path: Path | str = DEFAULT_DATA) -> list[Item]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    items = [
        Item(
            sku=r["sku"],
            name=r["name"],
            unit=r["unit"],
            on_hand=int(r["on_hand"]),
            reorder_level=int(r["reorder_level"]),
            unit_cost=Decimal(r["unit_cost"]),
            supplier=r["supplier"],
        )
        for r in raw["items"]
    ]
    log.debug("loaded %d items from %s", len(items), path)
    return items


def find(items: list[Item], sku: str) -> Item:
    for item in items:
        if item.sku == sku:
            return item
    raise UnknownItem(sku)
