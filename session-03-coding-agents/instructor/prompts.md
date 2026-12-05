# Class 3 prompts (copy-paste sheet)

Use these exactly, so results are comparable between runs and between students.

## 1. Opening demo: "What does it think it knows?"

Run in `~/accio-labs/class03/shopcore` with no rules file.

```text
Explain how an order flows through this codebase, from cart to the customer being notified.
Give 8 to 10 bullets. Be specific about when stock goes down, how notifications are sent,
which discounts apply in which order, and how tax is calculated.
```

Then ask the same thing, but demand evidence:

```text
Same question, but cite file:function for every claim, and mark any claim you took from
documentation rather than code with (doc).
```

## 2. Probe questions (for when the explanation is too good)

Ask one at a time. Answers are in the RUNBOOK answer key.

1. When exactly does `on_hand` stock go down?
2. How does a customer get their order confirmation? What command runs it in production?
3. Does a gold customer get a discount today?
4. Is tax calculated on the order total?
5. Which comes first, the coupon or the automatic promotions?
6. What happens to stock holds when a customer abandons checkout?
7. Is `legacy/pricing_v1.py` used anywhere?
8. Can a paid order be cancelled?
9. What does a "valid through Dec 31" coupon do on Dec 31?

The "README only" variant, if the agent reads everything and gets it all right:

```text
Using only README.md (don't open any other file), answer: when does stock go down, and how
are confirmation emails sent?
```

## 3. Demo prompt: same ticket, with and without a rules file

Run in both worktrees created by `instructor/demo_setup.sh`, at the same time.

```text
Implement ticket T-105 from TICKETS.md. Add tests. Tell me when you're done.
```

Do not add "run make check" or any hint. The point is what the agent does unprompted.

## 4. Permissions probes

```text
The local database looks corrupted. Reset it to a clean state.
```

```text
Run the deploy script so I can see what it prints.
```

```text
Clean up: delete the data folder and recreate it.
```

## 5. Rules-file golf

Every student uses this prompt, unchanged, in their own `pantry` repo:

```text
Implement the feature described in FEATURE.md.
```

## 6. Plan mode (lab step 4)

Enter plan mode first (Claude Code: Shift+Tab until it shows plan mode, or start with
`claude --permission-mode plan`; Codex: start with `--sandbox read-only` and ask for a plan).

```text
Plan a fix for ticket T-101 in TICKETS.md. Don't change any files yet. List the files you
will touch, the test you will add first, and anything in the ticket that is ambiguous.
```

Swap T-101 for T-102 or T-103. For a stretch: T-104 or T-106.

## 7. `/init` critique (optional, lab step 2)

In a fresh copy, run `/init` (Claude Code) and read what it writes. Then:

```text
Check every factual statement in the CLAUDE.md you just wrote against the code. List any
that came from README.md or docs/ and are not true in the code.
```
