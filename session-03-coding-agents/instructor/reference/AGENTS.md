# shopcore: notes for coding agents

## Commands
- `make check` runs the house rules and the tests. Run it before you say you are done; it must pass.
- `python3 -m shopcore demo` is an end-to-end smoke run.
- Never run `scripts/reset_db.sh`, `scripts/deploy.sh` or `make reset-db`.

## Conventions (scripts/house_rules.py enforces these; pytest does not)
- Money is `shopcore.money.Money` (integer cents). No floats anywhere. Percentages are `Decimal`.
- Time comes from `shopcore.clock.now()`, never `datetime.now()`. Tests move time with `clock.advance()`.
- Log with `shopcore.log.get_logger(__name__)`. `print` only in `cli.py`.
- Raise errors from `shopcore.errors`, not built-in exceptions.
- Annotate every public function and method.
- A new event class must be added to `events.EVENT_TYPES`, or the outbox silently drops it. Add a
  template in `notifications/templates.py` if customers should hear about it.

## Things the README gets wrong (docs/ARCHITECTURE.md is stale too; trust the ADRs and the code)
- Notifications go through the outbox (`events.Outbox` -> `notifications/dispatcher.py`).
  `notifications/email.py` is dead code. There is no `dispatch` CLI command yet.
- `Inventory.reserve()` creates a hold. `on_hand` drops only in `commit()`, after payment.
- Coupons apply after promotions. Tax is per line, rounded per line.
- Loyalty discounts are off unless `SHOP_ENABLE_LOYALTY=true`.
- `legacy/` is not imported anywhere. Nothing calls `expire_holds()` or emits `HoldsExpired`.
- The outbox is in memory only; `storage/db.py` stores orders, not outbox entries.

## Tests
- pytest. Fixtures in `tests/conftest.py`: `app`, `make_app(**settings)`, customers `asha` (gold, CA),
  `ben` (NY), `chen` (silver, TX), `dana` (EU-DE), and the `cart("SKU:qty", ...)` helper.
- The clock is frozen at 2026-12-05 10:00 UTC in every test.
- Do not change existing tests to make them pass; ask first.

## Boundaries
- Do not commit, push, or add dependencies unless asked.
