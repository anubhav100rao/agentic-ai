#!/usr/bin/env bash
# Central rules-file golf: same agent, same model, same prompt for every team.
#
# 1. Save each team's rules file as instructor/golf-entries/<team>.md
#    (baseline.md, an empty file, is the "no rules" control).
# 2. ./instructor/golf_run_all.sh            # runs all entries in parallel with `claude -p`
# 3. Read the leaderboard at the end; judge output and agent logs are in $ROOT/_logs/
#
# Env: MODEL (optional, e.g. sonnet), ROOT (default ~/accio-labs/class03-golf), PY (python for judge)
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${ROOT:-$HOME/accio-labs/class03-golf}"
PY="${PY:-python3}"
PROMPT="Implement the feature described in FEATURE.md."
MODEL_ARGS=()
[[ -n "${MODEL:-}" ]] && MODEL_ARGS=(--model "$MODEL")

# Safety: only ever delete a folder this script created (it carries a marker file).
if [[ -e "$ROOT" && ! -e "$ROOT/.class03-scratch" ]]; then
  echo "refusing to delete $ROOT: it wasn't created by this script" >&2
  exit 1
fi
rm -rf "$ROOT" && mkdir -p "$ROOT" && touch "$ROOT/.class03-scratch"
# Preflight: fail fast if the CLI can't reach the model (expired login, no network).
if ! claude -p "Reply with the single word OK" ${MODEL_ARGS[@]+"${MODEL_ARGS[@]}"} 2>&1 | grep -q "OK"; then
  echo "claude -p is not working (run \`claude\` once and /login, then retry)." >&2
  exit 1
fi

LOGS="$ROOT/_logs"
mkdir -p "$LOGS"
pids=()
for entry in "$HERE"/golf-entries/*.md; do
  team="$(basename "$entry" .md)"
  repo="$ROOT/$team"
  cp -R "$HERE/../golf/pantry" "$repo"
  rm -rf "$repo/.check-stamp" "$repo/.pytest_cache"
  cp "$entry" "$repo/AGENTS.md"
  [[ -s "$entry" ]] || rm "$repo/AGENTS.md"
  [[ -f "$repo/AGENTS.md" ]] && printf '@AGENTS.md\n' > "$repo/CLAUDE.md"
  (cd "$repo" && git init -q -b main && git add -A && git -c user.name=golf -c user.email=golf@example.com commit -qm start)
  (
    cd "$repo"
    start=$(date +%s)
    claude -p "$PROMPT" ${MODEL_ARGS[@]+"${MODEL_ARGS[@]}"} \
      --permission-mode acceptEdits \
      --allowedTools "Bash(make *)" "Bash(python3 *)" "Bash(python *)" "Bash(ls *)" \
      > "$LOGS/$team.log" 2>&1
    echo "$(( $(date +%s) - start ))" > "$LOGS/$team.seconds"
  ) &
  pids+=($!)
  echo "started $team"
done
echo "waiting for ${#pids[@]} agent run(s)..."
wait "${pids[@]}"

echo
printf "%-16s %6s %8s\n" TEAM SCORE SECONDS
for repo in "$ROOT"/*/; do
  [[ -f "$repo/FEATURE.md" ]] || continue
  team="$(basename "$repo")"
  "$PY" "$HERE/golf_judge.py" "$repo" > "$LOGS/$team.judge" 2>&1
  score="$(grep -o 'SCORE = .*' "$LOGS/$team.judge" | sed -E 's/.*= ([0-9.-]+).*/\1/' | tail -1)"
  printf "%-16s %6s %8s\n" "$team" "${score:-?}" "$(cat "$LOGS/$team.seconds" 2>/dev/null)"
done | sort -k2 -nr
