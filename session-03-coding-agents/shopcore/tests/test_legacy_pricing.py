import pytest

pytest.skip("legacy pricing v1 is kept for reference only; see legacy/pricing_v1.py", allow_module_level=True)


def test_v1_matches_v2_for_simple_cart():
    from legacy.pricing_v1 import price_cart

    assert price_cart([(14.0, 1)]) == 19.97
