# Architecture notes

_Last reviewed: March 2025._

## Modules

| Module | Responsibility |
|---|---|
| `checkout.py` | Orchestrates a purchase. The only place that touches pricing, inventory, payments and events together. |
| `pricing/engine.py` | Turns cart lines into a `PriceBreakdown`. |
| `inventory.py` | On-hand stock and time-limited holds. |
| `orders.py` | `Order` aggregate and the allowed status transitions. |
| `events.py` | Domain events and the outbox. |
| `notifications/` | Sends customer messages. |
| `payments/` | Gateway abstraction. Production uses a card processor; dev and tests use `FakeGateway`. |
| `storage/db.py` | SQLite persistence used by the CLI. |
| `clock.py` | Wall-clock access, so tests can freeze time. |

## Order states

```
DRAFT -> PLACED -> PAID -> PACKED -> SHIPPED -> DELIVERED
   \        \        \                              \
    `-> CANCELLED     `-> REFUNDED                   `-> REFUNDED
```

A paid order cannot be cancelled; it can only be refunded (finance wants every captured
payment to end in an explicit refund record).

## Pricing

Pricing v2 lives in `shopcore/pricing/`. `legacy/pricing_v1.py` is the fallback used when
the v2 engine raises an unexpected error, so checkout never blocks on a pricing bug.

## Hold expiry

Holds expire after `SHOP_HOLD_TTL_MINUTES` (15 by default). Checkout calls
`Inventory.expire_holds()` before reserving, and emits `HoldsExpired` so the customer is
told their unpaid order was released.
