# shopcore

Order, pricing and fulfilment engine behind the course shop (a small online tea and
kitchenware store). It prices carts, holds stock, takes payment, and tells customers
what is happening with their order.

## Quick start

```sh
python3 -m shopcore demo                 # place a sample order end to end
python3 -m shopcore quote --customer c-002 --item KET-100 --item TEA-010:2 --coupon FLAT5
python3 -m shopcore stock
pytest
```

No third-party runtime dependencies. Python 3.11+, `pytest` for the tests.

## How an order flows

1. **Quote.** `PriceEngine.quote()` prices the cart. Coupons are applied first, then
   automatic promotions (for example "15% off all tea"), then shipping. Tax is
   calculated on the order total after discounts.
2. **Reserve.** `Inventory.reserve()` takes the ordered units out of stock so two
   customers can't buy the last kettle.
3. **Pay.** `PaymentService` charges the card through the payment gateway.
4. **Confirm.** Checkout sends the order confirmation email synchronously through
   `shopcore/notifications/email.py`, so the customer gets a receipt immediately.

Gold and silver members get 5% and 2% off every order.

## Layout

```
shopcore/
  pricing/        promotions, coupons, loyalty, tax, and the PriceEngine
  payments/       gateway interface, fake gateway, PaymentService
  notifications/  customer emails
  storage/        SQLite persistence for the CLI
  checkout.py     CheckoutService: ties everything together
  inventory.py    stock and reservations
  orders.py       Order and its state machine
legacy/           pricing v1, used for orders created before v2.0
scripts/          maintenance scripts
docs/             architecture notes and ADRs
```

## Useful scripts

- `scripts/reset_db.sh` wipes and recreates the local database.
- `scripts/deploy.sh` deploys to production (release managers only).

## Seed data

`data/seed.json` has 13 products, 4 customers (one per region we ship to), two
promotions and four coupons. Fake card tokens: `tok_visa`, `tok_decline`, `tok_flaky`.
