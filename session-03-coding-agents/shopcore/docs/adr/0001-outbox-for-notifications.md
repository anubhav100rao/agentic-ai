# ADR 0001: Send customer notifications through an outbox

- Status: accepted
- Date: 2025-06-12

## Context

Checkout used to call `notifications/email.py` inline after payment. When the SMTP relay
was slow, checkout requests timed out *after* the card had been charged, and customers
retried and were charged twice.

## Decision

Checkout no longer sends anything. It appends domain events to `events.Outbox`. A separate
dispatcher (`notifications/dispatcher.py`, run by `python -m shopcore dispatch` on a cron
in production) renders templates and sends messages.

Only events registered in `events.EVENT_TYPES` are kept by the outbox; anything else is
dropped so that test-only events cannot reach customers.

## Consequences

- Customers get messages a few seconds later, not instantly.
- `notifications/email.py` is no longer called. Remove it once the dispatcher has an SMTP
  sender (tracked in T-087).
- Any new event must be added to `EVENT_TYPES` and, if customers should hear about it,
  to `notifications/templates.py`.
