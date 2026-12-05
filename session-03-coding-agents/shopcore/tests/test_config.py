import pytest

from shopcore.config import Settings, load_settings
from shopcore.errors import ConfigError
from shopcore.money import Money


def test_defaults():
    assert load_settings({}) == Settings()
    assert Settings().enable_loyalty is False


def test_env_overrides():
    s = load_settings({"SHOP_ENABLE_LOYALTY": "true", "SHOP_FREE_SHIPPING_CENTS": "7500"})
    assert s.enable_loyalty is True
    assert s.free_shipping_threshold == Money(7500)


def test_bad_value():
    with pytest.raises(ConfigError):
        load_settings({"SHOP_HOLD_TTL_MINUTES": "soon"})
