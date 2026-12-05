#!/usr/bin/env bash
# Class 3 lab setup. Copies the two lab repos OUTSIDE the course repo, as fresh git repos,
# so your coding agent can't read course or instructor files by accident.
#
#   ./session-03-coding-agents/setup_lab.sh            # -> ~/accio-labs/class03
#   ./session-03-coding-agents/setup_lab.sh /some/dir  # -> /some/dir
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/accio-labs/class03}"
mkdir -p "$DEST"

for src in shopcore golf/pantry; do
  name="$(basename "$src")"
  target="$DEST/$name"
  if [[ -e "$target" ]]; then
    echo "skip: $target already exists (delete it to start fresh)"
    continue
  fi
  cp -R "$HERE/$src" "$target"
  find "$target" \( -name __pycache__ -o -name .pytest_cache \) -type d -prune -exec rm -rf {} +
  rm -f "$target/.check-stamp" "$target"/data/*.db
  (
    cd "$target"
    git init -q -b main
    git config user.name >/dev/null 2>&1 || git config user.name "Student"
    git config user.email >/dev/null 2>&1 || git config user.email "student@example.com"
    git add -A
    git commit -qm "Initial import"
  )
  echo "ready: $target"
done

cat <<MSG

Next:
  cd "$DEST/shopcore" && make check      # should end with "passed"
  cd "$DEST/pantry"   && make check      # should end with "check: passed"
MSG
