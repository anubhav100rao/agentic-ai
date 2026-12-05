import pytest
from conftest import cart

from shopcore.errors import CouponRejected
from shopcore.money import Money


def labels(breakdown):
    return [a.label for a in breakdown.adjustments]


def test_tea_promotion_applies_to_tagged_lines_only(app, asha):
    b = app.engine.quote(asha, cart("TEA-010:2", "MUG-001", "INF-050"))
    assert labels(b) == ["15% off all tea"]
    assert b.adjustments[0].amount == Money(394)  # 285 on tea + 109 on the infuser
    assert b.merchandise_total == Money(3631)
    assert b.shipping == Money(795)
    assert b.tax_total == Money(147)  # tea is food (0%), mug 102, infuser 45
    assert b.total == Money(4573)


def test_threshold_discount_is_spread_across_lines(app, ben):
    b = app.engine.quote(ben, cart("KET-100", "BOOK-01", "TSH-300"))
    assert labels(b) == ["$10 off orders over $100"]
    assert [line.discount for line in b.lines] == [Money(561), Money(246), Money(193)]
    assert b.merchandise_total == Money(10400)
    assert b.shipping == Money(0)
    assert b.tax_total == Money(923)
    assert b.total == Money(11323)


def test_threshold_not_met(app, ben):
    b = app.engine.quote(ben, cart("KET-100", "BOOK-01"))
    assert labels(b) == []


def test_percent_coupon_applies_after_promotions(app, asha):
    b = app.engine.quote(asha, cart("TEA-010:2", "MUG-001", "INF-050"), coupon_code="WELCOME10")
    assert labels(b) == ["15% off all tea", "Coupon WELCOME10"]
    assert b.adjustments[1].amount == Money(364)
    assert b.total == Money(4193)


def test_coupon_codes_are_case_insensitive(app, asha):
    b = app.engine.quote(asha, cart("KET-100"), coupon_code="welcome10")
    assert b.coupon_code == "WELCOME10"


def test_min_spend_is_checked_after_promotions(app, asha):
    # 33.50 before the tea promotion, 28.47 after it: below WELCOME10's 30.00 minimum.
    with pytest.raises(CouponRejected) as exc:
        app.engine.quote(asha, cart("TEA-011:2", "TEA-010"), coupon_code="WELCOME10")
    assert exc.value.reason == "min_spend"


def test_fixed_coupon_is_allocated_by_line_value(app, ben):
    b = app.engine.quote(ben, cart("MUG-001", "CAN-700"), coupon_code="FLAT5")
    assert [line.net for line in b.lines] == [Money(1120), Money(880)]


def test_exclusive_coupon_switches_off_promotions(app, asha):
    b = app.engine.quote(asha, cart("KET-100", "TEA-011:2"), coupon_code="VIP25")
    assert labels(b) == ["Coupon VIP25"]
    assert b.merchandise_total == Money(6600)


def test_expired_and_unknown_coupons(app, asha):
    with pytest.raises(CouponRejected) as expired:
        app.engine.quote(asha, cart("KET-100"), coupon_code="AUTUMN20")
    assert expired.value.reason == "expired"
    with pytest.raises(CouponRejected) as unknown:
        app.engine.quote(asha, cart("KET-100"), coupon_code="NOPE")
    assert unknown.value.reason == "unknown"


def test_once_per_customer(app, asha):
    coupon = app.engine.coupons.lookup("WELCOME10", asha.id)
    app.engine.coupons.redeem(coupon, asha.id)
    with pytest.raises(CouponRejected) as exc:
        app.engine.quote(asha, cart("KET-100"), coupon_code="WELCOME10")
    assert exc.value.reason == "already_used"


def test_loyalty_is_off_by_default(app, asha):
    b = app.engine.quote(asha, cart("MUG-001"))
    assert b.merchandise_total == Money(1400)


def test_loyalty_when_enabled(make_app, asha, chen):
    app = make_app(enable_loyalty=True)
    gold = app.engine.quote(asha, cart("MUG-001"))
    assert labels(gold) == ["Gold member discount"]
    assert gold.merchandise_total == Money(1330)
    silver = app.engine.quote(chen, cart("BAG-200"))
    assert silver.merchandise_total == Money(1764)


def test_region_override(app, asha):
    b = app.engine.quote(asha, cart("MUG-001"), region="NY")
    assert b.tax_total == Money(124)  # 8.875% of 14.00
