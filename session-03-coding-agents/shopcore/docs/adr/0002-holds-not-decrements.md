# ADR 0002: Reserve stock with holds, decrement on payment

- Status: accepted
- Date: 2025-07-02

## Context

Decrementing on-hand stock when an order was placed meant abandoned and declined orders
left stock "stuck" until someone fixed it by hand.

## Decision

`Inventory.reserve()` creates a time-limited hold and leaves `on_hand` alone.
`available = on_hand - active holds`. `Inventory.commit(order_id)` decrements `on_hand`
only after payment succeeds. Declined payments call `release()`.

## Consequences

- Anything that reports stock must say which number it shows (on hand or available).
- Expired holds must be cleaned up; see `Inventory.expire_holds()`.
