# ADR 0004: Loyalty discounts behind a flag

- Status: accepted
- Date: 2025-09-30

The tier discounts in `pricing/loyalty.py` are implemented but finance has not approved
them. They only apply when `SHOP_ENABLE_LOYALTY=true`. The flag is off in every
environment, including production.
