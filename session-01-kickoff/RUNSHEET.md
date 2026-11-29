# Session 01: course kickoff (run sheet, ~90 min)

Deck: https://claude.ai/artifact/5YtvRUgWJ6tdmbbrkVA6E2 (speaker notes on every slide)

**Goal for today:** everyone leaves knowing the map (4 modules, one thread), how the
course runs, and what to set up before Module 01. No heavy code.

**Through-line:** "One model call is the easy part. Everything around it is engineering."
Keep coming back to two ideas: the agent loop (send → check for tool calls → run tools,
append results) and why a passing run needs tracing, monitoring and evals behind it.

## Before class (15 min)

- [ ] Fill the placeholders on slide 12 (sessions, duration, day/time, recordings, help channel, office hours)
      and the repo link on slide 16
- [ ] Have the starter agent-loop code ready to share for homework, with no API keys in it
- [ ] Open a shared doc/whiteboard with 4 columns: Module 01 | 02 | 03 | 04 (for the activity)

## Timeline

| Time | Slide | Do | Point |
|---|---|---|---|
| 0:00 | 1 Cover | Welcome, today's agenda | Map, logistics, one activity |
| 2:00 | 2 Hook | Tell it as a story: agent fixes a failing test; rerun with test runs timing out; then with a stale test tool | 5→13 calls, 3.6× tokens, same answer; stale tool: 0 errors, ~48k tokens |
| 6:00 | 3 Poll | Hands up per line, say counts aloud, **note them** | Calibrates pace per module |
| 10:00 | 4 Thesis | Slow down, read it | The loop around the model is the engineering |
| 12:00 | 5 Map | One sentence per card | Use it → Open it → Build it → Connect it |
| 15:00 | 6 Agent loop | Walk the 3-step loop | Every module is a different relationship with this loop |
| 18:00 | 7 Module 01 | Teaser: "what's in Claude Code's ~27.5k first-request tokens?" | Spec, rules file, tests, review; when not to delegate |
| 25:00 | 8 Module 02 | Teaser: same question twice, different answers | Sampling; hallucination is the same machinery |
| 31:00 | 9 Module 03 | Teaser: shell access, what stops a bad delete? Take 2–3 answers | Context, controls, measurement, money |
| 39:00 | 10 Module 04 | Teaser: agent buys something: whose card, who approves? | Identity and permission as engineering problems |
| 45:00 | 11 Outputs | Quick | "Done" always comes with evidence |
| 47:00 | 12 Logistics | Read filled-in details | Concept → live build → you build |
| 50:00 | 13 Ground rules | Emphasise 1 and 3 | Use AI freely, own every line; no employer code |
| 53:00 | 14 Setup | Optional: everyone runs `python --version` and `claude --version` / `codex --version` | Only "Now" rows are homework |
| 57:00 | 15 War stories | Pairs 5 / write 2 / share 8; drop stories into module columns | Makes the syllabus personal |
| 72:00 | 16 Homework | Explain item 02 (add a tool to the starter agent loop) | Function + schema + register it with the loop |
| 77:00 | 17 Q&A | Read headline, open floor | Why it works, and when it won't |
| 90:00 | | End | |

**If running short (60 min):** cut slide 11, trim each module slide to 4 min, activity to 10 min
(pairs 3 / write 1 / share 6).

## Activity mapping cheat sheet (slide 15)

| Story sounds like | Module |
|---|---|
| "Fixed" a test by changing the assertion; said done when it wasn't | 01 (specs, tests, review), 03 (evals) |
| Invented an API / function / flag | 02 (sampling, hallucination) |
| Looped, burned tokens, got slow | 03 (tracing, spend limits) |
| Ran a command you didn't expect, touched files it shouldn't | 03 (permissions, sandboxing, approvals) |
| Lost the plot in a long session, ignored an instruction | 01 (rules files, context), 03 (context, memory) |
| Acted on someone's account, data or money | 04 (identity, delegated access) |

Seed one of your own if the room is quiet.

## Likely questions

- **Claude or OpenAI?** Both, plus OpenRouter for one key across providers. The ideas transfer.
- **Need a GPU for Module 02?** No, the model is deliberately tiny.
- **Is LangGraph required?** We build the loop by hand first, then see what LangGraph adds.
- **Can I use my work repo?** Only if your employer allows it; otherwise personal or open source.
- **How is this different from just using Claude Code well?** Module 01 is that. Modules 02–04 are
  what you need to build and ship your own agents, not just drive someone else's.

## After class

- [ ] Write down poll counts and the activity board (photo or doc) in this folder
- [ ] Post the deck, [starter examples](../python-essentials/README.md),
      [setup checklist](../python-essentials/SETUP.md), and homework in the course channel
