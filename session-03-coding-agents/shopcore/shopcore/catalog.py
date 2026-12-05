"""Products and the catalog."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from shopcore.errors import NotFound
from shopcore.money import Money

TAX_CATEGORIES = {"standard", "food", "digital", "exempt"}


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: Money
    tags: frozenset[str] = field(default_factory=frozenset)
    weight_g: int = 0
    digital: bool = False
    tax_category: str = "standard"


class Catalog:
    def __init__(self, products: Iterable[Product]) -> None:
        self._by_sku = {p.sku: p for p in products}

    def get(self, sku: str) -> Product:
        try:
            return self._by_sku[sku]
        except KeyError:
            raise NotFound(f"no product with sku {sku}") from None

    def all(self) -> list[Product]:
        return sorted(self._by_sku.values(), key=lambda p: p.sku)

    def with_tag(self, tag: str) -> list[Product]:
        return [p for p in self.all() if tag in p.tags]
