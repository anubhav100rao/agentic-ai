"""Runtime settings, read from SHOP_* environment variables."""
from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

from shopcore.errors import ConfigError
from shopcore.money import Money

_TRUE = {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    default_region: str = "CA"
    # Loyalty discounts exist in pricing/loyalty.py but are switched OFF in every
    # environment until finance signs off (see docs/adr/0004-loyalty-flag.md).
    enable_loyalty: bool = False
    hold_ttl_minutes: int = 15
    free_shipping_threshold: Money = Money(5000)
    low_stock_threshold: int = 5
    db_path: str = "data/shop.db"


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    try:
        return Settings(
            default_region=env.get("SHOP_DEFAULT_REGION", "CA"),
            enable_loyalty=env.get("SHOP_ENABLE_LOYALTY", "").lower() in _TRUE,
            hold_ttl_minutes=int(env.get("SHOP_HOLD_TTL_MINUTES", "15")),
            free_shipping_threshold=Money(int(env.get("SHOP_FREE_SHIPPING_CENTS", "5000"))),
            low_stock_threshold=int(env.get("SHOP_LOW_STOCK_THRESHOLD", "5")),
            db_path=env.get("SHOP_DB_PATH", "data/shop.db"),
        )
    except ValueError as exc:
        raise ConfigError(f"bad SHOP_* setting: {exc}") from exc
