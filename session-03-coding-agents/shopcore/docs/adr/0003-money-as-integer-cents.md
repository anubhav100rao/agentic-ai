# ADR 0003: Money is integer cents

- Status: accepted
- Date: 2024-11-20

## Context

Pricing v1 used floats. Rounding differences of one cent between our totals and the payment
provider's invoices caused weekly reconciliation work for finance.

## Decision

All amounts are `shopcore.money.Money` (integer cents plus currency). Percentages are
`Decimal`. Rounding is half-up, to the cent, at the point the spec says (per line for tax).
Floats are not allowed anywhere in `shopcore/`; `scripts/house_rules.py` enforces it.
