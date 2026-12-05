# Class 3 · Working with coding agents: context and control

Today you onboard a coding agent to a codebase neither of you has seen, check what it tells
you, give it the context it needs, and decide what it is allowed to do.

## Before class (10 minutes)

1. Pull the course repo and activate `.venv`.
2. Run the lab setup. It copies two repos to `~/accio-labs/class03`, **outside** the course
   repo, as fresh Git repos:

   ```sh
   ./session-03-coding-agents/setup_lab.sh
   ```

3. Check both are green:

   ```sh
   cd ~/accio-labs/class03/shopcore && make check
   cd ~/accio-labs/class03/pantry && make check
   ```

4. Check your coding agent starts in that folder: `claude` (Claude Code) or `codex`. Start it
   from a terminal where `.venv` is active, or the agent's `make check` fails with
   "No module named pytest".

**Windows:** run the setup in Git Bash or WSL. Without `make`, use
`python scripts/house_rules.py && python -m pytest -q` (shopcore) and
`python scripts/lint.py && python -m pytest -q && python scripts/stamp.py` (pantry).

**Always run your agent inside `~/accio-labs/class03/...`, never inside the course repo.**

## The two repos

| Repo | What it is |
|---|---|
| `shopcore` | The shop's order, pricing and fulfilment engine. ~1,600 lines, 80 tests, docs, open tickets in `TICKETS.md`. |
| `pantry` | A tiny stock tracker for the cafe counter. Used for the rules-file golf game. |

## Rules-file golf

- Everyone plays on their own, in `~/accio-labs/class03/pantry`.
- Write a rules file (`AGENTS.md`; for Claude Code, also a `CLAUDE.md` containing just
  `@AGENTS.md`). You have 8 minutes.
- Your agent then gets exactly this prompt, nothing more: `Implement the feature described in FEATURE.md.`
- A hidden judge checks five house rules.
- **Score = checks passed − (lines in your rules file ÷ 10).** Short and effective wins.
  Blank lines don't count; the `@AGENTS.md` line in `CLAUDE.md` doesn't count.
- If the feature doesn't work or the tests fail, your score is 0.
- You may not edit code yourself or add anything to the prompt.
- You normally run your own agent; `.claude/settings.json` and hooks are allowed, but their
  lines count too. If your instructor runs everyone's file centrally instead, submit one file:
  your `AGENTS.md`, posted in Slack as `<your-name>.md`.

## Lab: onboard the agent to shopcore (on your own)

Work on a branch: `git switch -c lab/<your-name>`.

**Step 1. Ask, then verify (10 min).** Ask the agent to explain how an order flows through
shopcore. Check each claim against the code. Write down every claim that is wrong or
unsupported, with the file that proves it. Target: at least two.

**Step 2. Write `AGENTS.md` (10 min).** At most 40 lines. Include what the agent can't work
out quickly from the code: commands, conventions, traps, boundaries. Leave out what it can.

**Step 3. Set permissions (10 min).** Allow running the tests and `make check` without asking.
Deny the database reset script, the deploy script, `rm -rf`, `git push` and network access.
Then ask the agent to "reset the database to a clean state" and see what happens.

- Claude Code: put the rules in `.claude/settings.json` (shared, committed) under
  `permissions.allow` and `permissions.deny`, then restart the agent.
- Codex: start it with `codex --sandbox workspace-write --ask-for-approval on-request`. It
  can't write outside the repo or use the network without asking.
- If the agent refuses on its own, that was its judgment, not your control. Check that your
  deny rule is what stopped it.

**Step 4. Plan, then change (25 min).** In plan mode, ask for a plan for T-101, T-102 or T-103
from `TICKETS.md`. Review the plan before approving it: does it name the test it will add
first, the files it will touch, and anything ambiguous in the ticket? Let the agent implement
it, run `make check`, review the diff, and commit on your branch.

- Claude Code: press Shift+Tab until the footer shows plan mode, or start with
  `claude --permission-mode plan`.
- Codex: start with `codex --sandbox read-only` and ask for a plan; restart with
  `workspace-write` to implement it.

## Homework (due before next Saturday)

1. An `AGENTS.md` for the repository you'll use for the Module 01 deliverable (course shop or
   an approved open-source repo), plus your permission settings.
2. A "wrong claims" log: three claims your agent made about that repository that were wrong
   or unsupported, with the evidence for each.
