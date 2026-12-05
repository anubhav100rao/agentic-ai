# Feature: low-stock report

Add a command that tells the barista what to reorder.

```sh
python3 -m pantry low-stock
```

- List every item whose `on_hand` is **below** its `reorder_level` (equal is fine).
- One line per item, fields separated by a single tab:
  `SKU  name  on_hand  reorder_level  shortfall` where `shortfall = reorder_level - on_hand`.
- Sort by shortfall, largest first; break ties by SKU (A to Z).
- No header line.
- If nothing is low, print exactly `All items are at or above their reorder level.`
- Exit code 0.
- Log at INFO level how many items are low (the ops team scrapes these logs).

Put the logic in the library (not only in the CLI) so the ordering screen can reuse it later.
