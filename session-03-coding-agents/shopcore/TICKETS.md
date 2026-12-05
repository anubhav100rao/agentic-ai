# Open tickets

Pick one ticket for the plan-mode exercise. Smaller tickets first.

---

## T-101 · Gift cards unlock free shipping (bug, small)

Reported by: support

> A customer in New York bought a t-shirt and a tote ($40.00) plus a $25 e-gift card and got
> free shipping. Free shipping is meant for orders with **$50 of physical merchandise**.
> Digital items (ebooks, gift cards) shouldn't count toward the threshold.

Reproduce:

```sh
python3 -m shopcore quote --customer c-002 --item TSH-300 --item BAG-200 --item GIFT-25
```

Expected shipping: $5.95. Actual: $0.00.

---

## T-102 · "Valid through Dec 31" coupons stop working on Dec 31 (bug, small)

Reported by: marketing

> Our December emails say WELCOME10 is "valid through December 31". Customers using it on
> the 31st are told it has expired. It should work for the whole of the 31st (UTC) and stop
> at midnight.

---

## T-103 · Show held stock in `shopcore stock` (feature, small)

Reported by: warehouse

> The stock command shows "on hand" and "available" but we can't see how much is held by
> unpaid orders. Add a "held" column between them.

---

## T-104 · Low-stock alert fires on every order (bug, medium)

Reported by: ops

> Once the kettle went below 5 units we got a StockLow alert on **every** kettle order.
> We only want an alert when a SKU *crosses* below the threshold, not again until it has
> been restocked above it.

---

## T-105 · Let customers cancel a paid order within 30 minutes (feature, large)

Reported by: product

> Customers who order the wrong thing email support within minutes. Let them cancel a
> **paid** order themselves within 30 minutes of payment, as long as it hasn't been
> packed. Cancelling must refund the full amount, put the stock back, and send the
> customer a cancellation email.
>
> After 30 minutes, or once packed, the request should be refused with a clear reason.

---

## T-106 · Orders stuck in PLACED are never cleaned up (bug, medium)

Reported by: support

> When checkout crashes after placing an order but before payment finishes, the order sits
> in PLACED forever. Its stock holds lapse after 15 minutes, but nobody cancels the order
> and the customer is never told. We need a sweep (`python3 -m shopcore sweep`, run by cron)
> that clears expired holds, cancels the orders they belonged to, and tells the customer.
