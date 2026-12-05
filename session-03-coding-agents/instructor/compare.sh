#!/usr/bin/env bash
# After the demo: run the house rules and tests in both worktrees and summarise the diffs.
set -uo pipefail
ROOT="${1:-$HOME/accio-labs/class03-demo}"
PY="${PY:-python3}"
for side in norules rules; do
  dir="$ROOT/shopcore-$side"
  echo "================ $side ================"
  (cd "$dir" && git add -A -N . && git diff --stat HEAD | tail -1)
  (cd "$dir" && $PY scripts/house_rules.py | tail -15)
  (cd "$dir" && $PY -m pytest -q 2>&1 | tail -1)
  echo "datetime.now / print / float added:"
  (cd "$dir" && git diff HEAD -- shopcore | grep -E '^\+.*(datetime\.now|print\(|float\(|[0-9]\.[0-9]+)' | grep -v '^+++' || echo "  none")
  echo "EVENT_TYPES touched:"
  (cd "$dir" && git diff HEAD -- shopcore/events.py | grep -E '^\+.*(EVENT_TYPES|Cancel)' || echo "  no")
done
