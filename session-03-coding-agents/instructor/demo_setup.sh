#!/usr/bin/env bash
# Instructor demo: the same ticket, with and without a rules file, side by side.
# Creates ~/accio-labs/class03-demo/shopcore with two worktrees:
#   shopcore-norules  (branch demo/no-rules)  plain repo
#   shopcore-rules    (branch demo/rules)     + AGENTS.md, CLAUDE.md, .claude/ from reference/
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:-$HOME/accio-labs/class03-demo}"
# Safety: only ever delete a folder this script created (it carries a marker file).
if [[ -e "$ROOT" && ! -e "$ROOT/.class03-scratch" ]]; then
  echo "refusing to delete $ROOT: it wasn't created by this script" >&2
  exit 1
fi
rm -rf "$ROOT" && mkdir -p "$ROOT" && touch "$ROOT/.class03-scratch"
"$HERE/../setup_lab.sh" "$ROOT" >/dev/null
rm -rf "$ROOT/pantry"

cd "$ROOT/shopcore"
git worktree add -q -b demo/no-rules "$ROOT/shopcore-norules"
git worktree add -q -b demo/rules "$ROOT/shopcore-rules"
cp "$HERE/reference/AGENTS.md" "$HERE/reference/CLAUDE.md" "$ROOT/shopcore-rules/"
cp -R "$HERE/reference/.claude" "$ROOT/shopcore-rules/"
(cd "$ROOT/shopcore-rules" && git add -A && git commit -qm "Add rules file, permissions and guard hook")

cat <<MSG
Demo worktrees ready:
  left pane:   cd "$ROOT/shopcore-norules" && claude
  right pane:  cd "$ROOT/shopcore-rules"   && claude
Prompt for both: see instructor/prompts.md, "Demo prompt".
Afterwards:     "$HERE/compare.sh" "$ROOT"
MSG
