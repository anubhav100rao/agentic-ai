from datetime import datetime, timezone

import pytest

from shopcore import clock
from shopcore.app import App, build_app
from shopcore.config import Settings
from shopcore.customers import Customer
from shopcore.orders import OrderLine
from shopcore.seed import load_seed

# Every test runs at this instant unless it moves the clock itself.
NOW = datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def frozen_clock():
    with clock.frozen(NOW):
        yield NOW


@pytest.fixture
def seed():
    return load_seed()


@pytest.fixture
def settings():
    return Settings()


@pytest.fixture
def app(seed, settings) -> App:
    return build_app(seed, settings)


@pytest.fixture
def make_app(seed):
    """Build an App with overridden settings: make_app(enable_loyalty=True)."""

    def _make(**overrides) -> App:
        return build_app(load_seed(), Settings(**overrides))

    return _make


@pytest.fixture
def asha(seed) -> Customer:  # gold, CA
    return seed.customers["c-001"]


@pytest.fixture
def ben(seed) -> Customer:  # standard, NY
    return seed.customers["c-002"]


@pytest.fixture
def chen(seed) -> Customer:  # silver, TX
    return seed.customers["c-003"]


@pytest.fixture
def dana(seed) -> Customer:  # standard, EU-DE
    return seed.customers["c-004"]


def cart(*items: str) -> list[OrderLine]:
    """cart("TEA-010:2", "MUG-001") -> order lines."""
    lines = []
    for item in items:
        sku, _, qty = item.partition(":")
        lines.append(OrderLine(sku, int(qty or "1")))
    return lines
