# Session 01: course kickoff (run sheet, ~75 min)

Deck: https://claude.ai/artifact/5YtvRUgWJ6tdmbbrkVA6E2 (speaker notes on every slide)

**Goal:** everyone leaves knowing what the course covers, why it matters, and how it runs.

**Through-line:** three real stories of agents going wrong. Each module slide points back
to the story it would have prevented ("Story: …" tags on the slides).

| Story | What happened | Missing piece | Module |
|---|---|---|---|
| The deleted database (Replit, Jul 2025) | Coding agent wiped a production DB during a code freeze; its account of what it did was wrong | Sandbox, human approval for destructive actions | 01, 03 |
| The invented policy (Cursor, Apr 2025) | AI support bot invented a "one device per subscription" policy; users cancelled | Grounding in real docs, citations (RAG) | 02, 03 |
| The chatbot's promise (Air Canada, Feb 2024) | Website chatbot gave wrong bereavement-fare advice; tribunal made the airline pay | Evals, limits on what the agent may promise | 03, 04 |

## Before class

- [ ] Have the Slack invite / channel name ready to share
- [ ] Skim the three stories once more (details are in slide 3's notes)

## Timeline

| Time | Slide | Do | Point |
|---|---|---|---|
| 0:00 | 1 Cover | Welcome, today's plan | No heavy code today |
| 2:00 | 2 Poll | Hands up for highest true step; say counts aloud, note them | Step 5 is where it gets real → |
| 6:00 | 3 Three stories | ~2 min each, one question to the room per story | "None of these needed a smarter model" |
| 14:00 | 4 Thesis | Slow down | The gaps were around the model |
| 16:00 | 5 Four parts | One sentence per card, point at the story tags | Every module answers a story |
| 19:00 | 6 Module 01 | Walk the practice cards in pairs | Run the agent like a teammate you manage |
| 27:00 | 7 Module 02 | Walk the diagram with "The cat sat on the …" | Hallucination = sampling something fluent and false |
| 35:00 | 8 Module 03 (1/3) | Workflow vs agent vs orchestration | Use the least autonomy that does the job |
| 41:00 | 9 Module 03 (2/3) | RAG diagram, the "I don't know" path | Fix for the invented policy |
| 46:00 | 10 Module 03 (3/3) | Read the question on each card | Six questions before going live |
| 52:00 | 11 Module 04 | Hub diagram; ask "whose card, who approves?" | Who does the agent act for? |
| 58:00 | 12 Outputs | Quick | "Done" comes with evidence |
| 60:00 | 13 Logistics | Slack, work after each lesson, slides + GitHub shared | |
| 62:00 | 14 Setup | Only the "Now" rows before next session | |
| 65:00 | 15 Q&A | Read headline, open floor | |

**If short on time:** shorten the stories to ~1 min each and skip slide 12.

## Likely questions

- **Claude or OpenAI?** Both, plus a gateway like OpenRouter; the ideas transfer.
- **Need a GPU for Module 02?** No, the model is deliberately tiny.
- **Do we use frameworks?** Yes, but we build things by hand first so you know what a framework does for you.
- **Can I use my work repo?** Only if your employer allows it; otherwise personal or open source.
- **Were those stories just bad luck?** No: each had a missing safeguard you'll build in this course.

## After class

- [ ] Note the poll counts in this folder
- [ ] Post deck, setup checklist and the first piece of work in Slack
