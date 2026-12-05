"""Load data/seed.json into domain objects."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from shopcore.catalog import Catalog, Product
from shopcore.customers import Customer, Tier
from shopcore.errors import ConfigError
from shopcore.money import Money
from shopcore.pricing.coupons import Coupon, CouponKind
from shopcore.pricing.promotions import PercentOffTag, Promotion, ThresholdDiscount

DEFAULT_SEED = Path(__file__).resolve().parent.parent / "data" / "seed.json"


@dataclass(frozen=True)
class Seed:
    catalog: Catalog
    stock: dict[str, int]
    customers: dict[str, Customer]
    promotions: list[Promotion]
    coupons: list[Coupon]


def _day_start(value: str) -> datetime:
    return datetime.combine(date.fromisoformat(value), time.min, tzinfo=timezone.utc)


def _product(raw: dict[str, Any]) -> Product:
    return Product(
        sku=raw["sku"],
        name=raw["name"],
        price=Money.of(raw["price"]),
        tags=frozenset(raw.get("tags", [])),
        weight_g=int(raw.get("weight_g", 0)),
        digital=bool(raw.get("digital", False)),
        tax_category=raw.get("tax_category", "standard"),
    )


def _promotion(raw: dict[str, Any]) -> Promotion:
    starts, ends = _day_start(raw["starts_on"]), _day_start(raw["ends_on"])
    if raw["type"] == "percent_off_tag":
        return PercentOffTag(raw["id"], raw["label"], raw["tag"], Decimal(raw["pct"]), starts, ends)
    if raw["type"] == "threshold":
        return ThresholdDiscount(
            raw["id"], raw["label"], Money.of(raw["min_subtotal"]), Money.of(raw["amount_off"]), starts, ends
        )
    raise ConfigError(f"unknown promotion type {raw['type']}")


def _coupon(raw: dict[str, Any]) -> Coupon:
    return Coupon(
        code=raw["code"],
        kind=CouponKind(raw["kind"]),
        value=Decimal(raw["value"]),
        min_spend=Money.of(raw["min_spend"]),
        expires_at=_day_start(raw["valid_through"]),
        exclusive=bool(raw.get("exclusive", False)),
        once_per_customer=bool(raw.get("once_per_customer", False)),
    )


def load_seed(path: Path | str = DEFAULT_SEED) -> Seed:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    customers = {
        c["id"]: Customer(c["id"], c["email"], c["name"], c["region"], Tier(c["tier"])) for c in data["customers"]
    }
    return Seed(
        catalog=Catalog(_product(p) for p in data["products"]),
        stock={sku: int(qty) for sku, qty in data["stock"].items()},
        customers=customers,
        promotions=[_promotion(p) for p in data["promotions"]],
        coupons=[_coupon(c) for c in data["coupons"]],
    )
