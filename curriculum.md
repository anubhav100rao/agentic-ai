# Agentic AI course: detailed curriculum

24 classes · 3 hours each · Saturday and Sunday · 12 weekends · 72 contact hours

This document expands the [syllabus](syllabus.md) into a class-by-class plan: what we teach, how each three-hour block runs, the simulations we use, what students build, and how we assess it. Classes 1 and 2 reuse material that already exists in this repository ([kickoff run sheet](session-01-kickoff/RUNSHEET.md), [X-ray demo](xray-demo/README.md), [Python essentials](python-essentials/README.md)).

---

## 1. The course at a glance

| Weekend | Saturday | Sunday | Module | Due that weekend |
|---|---|---|---|---|
| 1 | C1 Kickoff, setup, first API call | C2 The agent loop, X-rayed | Orientation | Setup check |
| 2 | C3 Working with coding agents: context and control | C4 Embeddings and semantic search (theory) | 01 Engineer with AI | |
| 3 | C5 Reviewing agent work, choosing models, when not to delegate | C6 An AI-powered service with FastAPI | 01 Engineer with AI | |
| 4 | C7 Tokens, and embeddings from the inside | C8 Attention and the transformer block | 02 Understand the model | **Module 01 deliverable** (Sat) |
| 5 | C9 Pre-training: watching a model learn | C10 Fine-tuning, preference tuning and hallucination | 02 Understand the model | |
| 6 | C11 Tool use from scratch, across providers | C12 Workflows vs agents, and LangGraph | 03 Build the agent | **Module 02 deliverable** (Sat) |
| 7 | C13 Context engineering and memory | C14 RAG I: retrieval that works | 03 Build the agent | **Capstone proposal** (Sat) |
| 8 | C15 RAG II: grounded answers, citations, "I don't know" | C16 Security: permissions, sandboxing, human approval | 03 Build the agent | |
| 9 | C17 Evaluations: proving it works | C18 Shipping: deployment, tracing, spend limits (game day) | 03 Build the agent | |
| 10 | C19 MCP: connecting agents to tools | C20 Agents talking to agents, and agents using browsers | 04 See the bigger picture | **Module 03 deliverable** (Sat) |
| 11 | C21 Identity, delegated access and data protection | C22 Agentic commerce and the limits of autonomy | 04 See the bigger picture | Capstone checkpoint (Sat) |
| 12 | C23 Capstone build sprint and dry runs | C24 Demo day and what's next | Capstone | **Module 04 memo** (Sat), **Capstone** (Sun) |

Time split: Orientation 2 classes · Module 01 4 · Module 02 4 · Module 03 8 · Module 04 4 · Capstone 2. Module 03 gets the most time because it is where the course promise ("reliable enough to ship") is earned.

---

## 2. Who this is for

**Prerequisites (check in a short placement quiz before Class 1):**

- Comfortable writing Python functions, classes and tests; can read a stack trace.
- Uses Git from the command line (branch, commit, push, open a PR).
- Has used a terminal and can install software.
- No machine learning background needed. No GPU needed (Colab covers the one GPU lab).

**Not required but helpful:** HTTP and JSON APIs, SQL basics, Docker basics.

**By the end, students can:**

1. Ship a tested change in an unfamiliar repository with a coding agent, and explain every line they accepted.
2. Explain, with their own trained model, how tokens, attention, training and sampling produce fluent text, and why that text can be false.
3. Build an agent that uses tools, retrieves with citations, asks a human before risky actions, and is measured by an evaluation suite in CI.
4. Deploy it with tracing and hard spend limits, and debug it from traces when it misbehaves.
5. Connect agents to the wider ecosystem (MCP, other agents, payments) and argue where autonomy should stop.

---

## 3. Design principles

1. **Build it by hand first, then use the framework.** Every framework we use (LangGraph, MCP SDKs) is introduced after students have written the 50-line version, so they know what it buys them.
2. **Use the least autonomy that does the job.** Workflow before agent; read tools before write tools; human approval before irreversible actions.
3. **"Done" comes with evidence.** Every deliverable ships with tests, eval results, traces or a cost table. "It worked when I tried it" is not evidence.
4. **Three stories run through the whole course.** From the kickoff: the deleted database (Replit, Jul 2025), the invented policy (Cursor, Apr 2025), the chatbot's promise (Air Canada, Feb 2024). Each relevant class names the story it answers, and the capstone must show which controls would have prevented each.
5. **One running project.** Students grow the same system all course, so skills compound instead of resetting each week.
6. **Every class has something physical or playful.** A simulation (unplugged role-play, game or fault-injection drill) in each class makes abstract ideas stick and breaks up three hours of screen time.

---

## 4. The running project: ShopDesk

A support and operations agent for a small online shop. It extends the `shop/` package from the X-ray demo (the cart with the tax-before-discount bug), so students meet it in Class 2.

| Stage | Class | What ShopDesk becomes |
|---|---|---|
| v0 | C4–C6 | The shop's product search, explained three ways (keyword, semantic, hybrid) in C4; a new feature built spec-first with a coding agent; then a FastAPI service with a streaming `/ask` endpoint and structured intent classification |
| Model lab | C7–C10 | A tiny GPT trained on shop product text; a small model fine-tuned to the shop's support voice that confidently invents a refund policy (the Cursor story, reproduced) |
| v1 | C11 | Tool-using agent: `get_order`, `search_products`, `get_shipping_status`, `create_return_request` |
| v2 | C12–C13 | LangGraph workflow with routing, Postgres checkpoints, human-approval interrupts and long-term memory |
| v3 | C14–C15 | RAG over the shop's policy handbook with hybrid search, verified citations and an "I don't know" path |
| v4 | C16–C18 | Hardened (permissions, sandbox, approvals, audit log), evaluated in CI, deployed with tracing and budgets |
| v5 | C19–C22 | Exposed as an MCP server with OAuth scopes, talking to a warehouse agent, able to check out with Stripe test mode under a spending mandate |

**Instructor-built assets for ShopDesk** (see section 9 for when each is needed): starter repo with seed data (customers, orders, products, shipments), a ~40-document policy handbook with deliberately conflicting old and new versions, and mock services (carrier tracking site, flaky LLM proxy, chaos proxy).

---

## 5. Anatomy of a class

### Default three-hour run of show

| Time | Block | Purpose |
|---|---|---|
| 0:00–0:15 | **Warm-up** | Five-question recap quiz (or homework show-and-tell). Surfaces gaps from last time. |
| 0:15–1:00 | **Concept + live demo** | One idea, taught with a working demo. Slides are minimal; code and traces do the talking. |
| 1:00–1:30 | **Simulation** | Unplugged role-play, game or drill that makes the idea physical. |
| 1:30–1:40 | Break | |
| 1:40–2:40 | **Lab** | Students build the next ShopDesk piece in pairs. TAs circulate. A stretch goal for fast finishers. |
| 2:40–3:00 | **Debrief + exit ticket** | Two or three pairs show results; one-question exit ticket ("What would have prevented X?"); homework briefed. |

Individual classes below shift these blocks when a simulation or lab needs more time.

### Weekly rhythm

- **Saturday introduces, Sunday extends.** Saturday's lab output is Sunday's starting point, so there is no overnight homework between them.
- **Homework is set on Sunday and due before the next Saturday.** Expect 3–5 hours per week.
- **Module deliverables are due on Saturday morning** so the warm-up can include peer review.
- **Pairs rotate every module** so students work with at least four different people.
- **Office hours:** one online session mid-week (suggested Wednesday evening, 1 hour).

---

## 6. Class-by-class plan

### Orientation

#### Class 1 · Sat · Kickoff, setup and the first API call

**Goal:** Everyone knows the arc of the course and leaves with a working environment and a successful model call.

| Time | Block |
|---|---|
| 0:00–1:15 | Kickoff deck, run as in the [session 01 run sheet](session-01-kickoff/RUNSHEET.md): opening poll, the three stories, the four modules, logistics |
| 1:15–1:25 | Break |
| 1:25–2:30 | **Install party** (lab): follow [SETUP.md](python-essentials/SETUP.md). Students who finish early pair with someone who is stuck. Run `01_files.py`, `02_tools.py`, then `03_openai_call.py` with their own key in `.env` |
| 2:30–2:50 | **Mini-demo:** what a model call really is. Show the raw request and response JSON, token counts and cost. Change one word in the prompt, show a different answer |
| 2:50–3:00 | Exit ticket: "Name one task you would love an agent to do for you, and one thing that could go wrong." |

**Homework:** finish setup until `xray-demo/scripts/check.sh` prints READY. Read the three story summaries. Write the exit-ticket answer up as a short paragraph (it seeds capstone ideas).

**Instructor notes:** have three pre-funded fallback keys with tight spend caps for anyone whose card or account setup fails. Collect Windows students into one corner with a TA; most setup issues are PowerShell activation and Docker.

#### Class 2 · Sun · The agent loop, X-rayed

**Goal:** Students see that an agent is a loop around a stateless model, and can read a trace of that loop.

| Time | Block |
|---|---|
| 0:00–0:10 | Setup triage |
| 0:10–0:45 | **Simulation: Be the agent loop** (below) |
| 0:45–1:05 | Demo: Claude Code fixes the failing `shop/` tests (the tax-before-discount bug) |
| 1:05–1:25 | Walk through `nano_agent.py` (92 lines) and `docs/agent_loop.html` with the arrow keys |
| 1:25–1:35 | Break |
| 1:35–2:25 | **Lab:** run `nano_agent.py` under Phoenix tracing. Then `FAULT=timeout` (agent recovers) and `FAULT=stale` (runaway loop). Worksheet: how many LLM calls? Which tool output caused the loop? How many tokens did the loop waste? |
| 2:25–2:45 | Stretch lab: add `multiply` to `04_agent_loop.py`; add a `max_steps` guard to `nano_agent.py` |
| 2:45–3:00 | Debrief: "What would have stopped the runaway loop?" (step limit, budget, checking that tool output is fresh) |

**Simulation: Be the agent loop (unplugged, 35 min).** Groups of four. Roles: **User** (has a goal card, "Why hasn't order 1042 arrived?"); **Model** (can only write one card per turn: either a final answer or a tool request like `get_order(1042)`; never sees the database); **Runtime** (holds the printed orders and shipments sheet, executes tool requests literally, writes back the result); **History keeper** (writes the full transcript on a whiteboard and hands the *whole* transcript to the Model every turn; the Model forgets everything between turns). Round 2: the Runtime is told to answer one call with "error: timeout". Round 3: the History keeper "runs out of whiteboard" and must summarise. Debrief points: the model never runs anything; the history is re-sent every turn; errors and truncation are things the loop must handle, not the model.

**Homework:** add a step limit and a running cost counter to `nano_agent.py`; submit a screenshot of a trace and a five-sentence explanation of what each span is.

---

### Module 01 · Engineer with AI (C3–C6)

**Module outcome:** students use coding agents like a teammate they manage: they give it context, write the spec, constrain what it may do, and review what it changes.

**Class 4 is a deliberate theory break.** Embeddings and semantic search are hard, and they come back three times (C7, C14, C15), so we teach them once, early and in full. The spec-first work that used to fill Class 4 is now Class 4's homework (spec and failing tests for the deliverable), peer-reviewed in Class 5's warm-up.

**Module deliverable (due Weekend 4 Saturday):**
1. A pull request in an existing repository (the course shop or an approved open-source repo) containing a written spec, tests written before the implementation, the agent-assisted implementation, and a review note listing every problem they caught in the agent's output.
2. ShopDesk API v0: a FastAPI service with a streaming endpoint, structured output, tests with a mocked model, and a per-request cost log.

#### Class 3 · Sat · Working with coding agents: context and control

**Goal:** Students know what is in a coding agent's context and how to shape and constrain it.

**Concepts:**
- What the agent actually sees: system prompt, rules files (`CLAUDE.md`, `AGENTS.md`), files it chose to read, tool output. If the context is wrong, the agent is confidently wrong.
- Plan first, then edit. Asking the agent to explain the repository and then checking its claims against the code.
- Permissions: allowlists for commands, denying destructive commands, keeping the agent away from production credentials.
- Git as the safety net: work on a branch, commit small, use worktrees for parallel attempts, never let the agent push to `main`.
- Brief tour of skills, commands and hooks as ways to make good behaviour repeatable.

**Demo:** the same task given to an agent in a repository with and without a rules file. Compare the two diffs side by side: test command, style, files touched.

**Simulation: Rules-file golf (30 min).** Each student gets a small repository with five hidden house-style checks (uses `pytest`, no `print` in library code, type hints on public functions, uses the project's logger, runs `make check` before finishing). Each student writes an `AGENTS.md`, then runs the same feature request through the agent. Score = checks passed − (lines in the rules file ÷ 10). Debrief: what a rules file should say (commands, conventions, boundaries) and what it should not (essays).

**Lab:** onboard an agent to an unfamiliar repository: `shopcore`, the shop's order and pricing engine, with stale docs planted on purpose (materials in `session-03-coding-agents/`).
1. Ask the agent to explain the architecture. Verify each claim by reading code. Log at least one wrong or unsupported claim.
2. Write an `AGENTS.md` for the repo.
3. Configure permissions: allow running tests, deny `rm -rf`, deny network calls, deny edits outside the repo.
4. Make one small change in plan mode, review the plan before approving it.

**Homework:** `AGENTS.md` for the repo they will use for the module deliverable, plus a "wrong claims" log.

#### Class 4 · Sun · Meaning as geometry: embeddings and semantic search

**Goal:** Students can explain how a search finds "something to keep my coffee hot" when no product contains those words, and why the same method ranks a bag that is *not* waterproof first for "waterproof bag".

Materials: [run sheet](session-04-embeddings/RUNSHEET.md), [student handout](session-04-embeddings/STUDENT.md), and an offline [demo](session-04-embeddings/demo/README.md) that runs keyword, semantic and hybrid search side by side on a 40-product tea shop with a local embedding model (EmbeddingGemma, no API key).

A theory class: slides, whiteboard and one terminal demo, no student laptops.

**Concepts:**
- Keyword search: the inverted index, BM25 in three intuitions, stopwords, and the vocabulary problem. BM25's limits shown on the tea shop (synonyms, one word with several meanings, negation, word order, spelling, numbers, zero results), the classic patches (synonym lists, stemming, fuzzy matching, phrase search, Boolean NOT, per-language analysers, learning to rank) and the catch in each, and why BM25 is not obsolete: it still wins on exact IDs, rare words and new names, and is one half of most production search.
- Vectors from scratch: a vector as a point or an arrow; what one number means (designed axes vs learned ones); add, scale, length, dot product, normalise, average; dot product, cosine and distance (a worked 3-D example, and why they agree for length-1 vectors); storage (768 float32 numbers = 3 KB, the catalogue as a matrix); brute-force search as one matrix multiplication and a sort.
- Meaning as coordinates: the distributional hypothesis, word2vec and its caveats (analogies, learned bias), reading a 2D projection honestly; why real scores never reach 0, and why thresholds must be measured.
- How embedding models are made: contextual sentence vectors, contrastive training with in-batch and hard negatives, multilingual and image–text spaces (CLIP), query/document prefixes, bi-encoders vs cross-encoders, Matryoshka embeddings, choosing a model, re-embedding on model change.
- Searching at scale: brute force vs approximate nearest neighbours, IVF, HNSW, quantization, recall; what a vector database adds; the filtering trap.
- Failures and fixes: negation, numbers, identifiers, "always answers", similar vs relevant, long text; hybrid search with reciprocal rank fusion (plain, weighted, and routing IDs to BM25), where each of keyword, semantic and hybrid wins, metadata filters, rerankers, query rewriting, HyDE, thresholds; measuring with recall@5 and MRR.
- Beyond search: recommendations, duplicates, clustering, few-shot classification, semantic caching, and embedding inversion as a privacy risk.

**Demo:** `python demo.py vectors` (one real vector: its numbers, the operations, its size, a brute-force search), `python demo.py tour` (ten queries: the hook, typos, Hindi, SKUs, negation, prices, a question with no answer) and `python demo.py eval` (20 labelled queries; recall@5 / MRR: keyword 0.56 / 0.57, semantic 0.95 / 0.88, plain hybrid 0.90 / 0.85, hybrid with IDs routed to BM25 0.95 / 0.93: plain fusion isn't automatically better, a tuned hybrid is best).

**Activities:** *Human embedding* (place 12 product cards on two axes, then add a third); *Find your pair* (contrastive training as a room mixer); *Human HNSW* (greedy graph search vs brute force, and the local-minimum trap); *Keyword or meaning?* (quick-fire vote).

**Homework:** break the tea shop (one query each where keyword wins, semantic wins, and both fail; add them to the labelled set and report recall@5), plus the spec and failing tests for the module deliverable.

#### Class 5 · Sat · Reviewing agent work, choosing models, and when not to delegate

**Goal:** Students catch what agents get wrong, and choose model, cost and level of delegation deliberately.

**Warm-up:** peer review of the spec and failing tests set as Class 4 homework, in pairs, against the spec checklist in the [Class 4 handout](session-04-embeddings/STUDENT.md).

**Concepts:**
- A review checklist for agent diffs: does it meet the spec; are tests meaningful (no tautologies, not mocking the thing under test); scope creep and unrelated files; deleted or weakened tests; swallowed exceptions; new dependencies; secrets; matches conventions.
- An AI reviewer as a second opinion, never the only one.
- CI with GitHub Actions as the non-negotiable gate.
- Model choice: capability, latency and cost; input, output and cached token prices; reasoning effort; when a small model is enough.
- When not to delegate: unclear goals, irreversible operations, security-critical code, code you need to learn, edits that are faster by hand, work where nobody can verify the result.

**Simulation 1: Spot the plant (30 min).** The instructor prepares six agent-written PRs, each with one planted defect: a test that asserts nothing, a swallowed exception, a hardcoded API key, an off-by-one in rounding, a silently edited unrelated file, a deleted failing test. Teams have 20 minutes; one point per defect found with its line number, minus one per false alarm.

**Simulation 2: Delegation auction (25 min).** Twelve task cards (rename a variable across the repo; write a regex; run a production database migration; design the auth model; triage a flaky test; write a script that deletes customer data; explain a legacy module; bump a dependency). Teams place each on a 2×2 of *reversibility* × *verifiability*, then choose: delegate fully / delegate with review / pair with the agent / do it by hand. The instructor reveals their placement and the reasoning; the "deletes customer data" card links back to the Replit story.

**Lab:** open the PR on GitHub with CI running the tests. Run the same task with a small and a frontier model; record tokens, cost, wall time and review findings in a shared class spreadsheet. Use the numbers for a quick estimate: "50 engineers, 30 agent tasks each per day: what does a month cost on each model?"

**Homework:** finish the deliverable PR with the review note.

#### Class 6 · Sun · An AI-powered service with FastAPI

**Goal:** Students put a model call inside a real service that survives a misbehaving provider.

**Concepts:**
- Calling a model from application code is different from coding with an agent: it runs for every user, every time.
- Structured outputs with Pydantic schemas; validating and retrying on bad output.
- Streaming with server-sent events.
- Timeouts, retries with backoff, idempotency, and what to show the user when the model fails.
- A thin provider adapter so OpenAI, Anthropic and OpenRouter are interchangeable.
- Prompts as code: versioned, reviewed and tested. Logging tokens and cost for every request.

**Demo:** build `/summarize-order` live with a coding agent, first as a blocking endpoint, then streaming.

**Simulation: Flaky provider (30 min).** The instructor runs a mock LLM proxy that randomly returns 429s, 500s, ten-second stalls and malformed JSON. Teams point their service at it and run a load script. A live leaderboard shows success rate and p95 latency. Teams get two rounds with a fix in between.

**Lab:** ShopDesk API v0.
- `POST /ask` streams an answer about the product catalogue and returns a structured intent `{intent, order_id?, urgency}`.
- `GET /health`.
- Tests with a mocked model (no network in tests).
- A cost log line per request.

**Homework:** finish the Module 01 deliverable (due Saturday).

---

### Module 02 · Understand the model (C7–C10)

**Module outcome:** the model stops being mysterious. Students build the core pieces, watch training, and connect sampling and training choices to behaviour, including hallucination.

**Module deliverable (due Weekend 6 Saturday):**
1. A tiny GPT repo or notebook: tokenizer, model, training loop, sampling with temperature, top-k and top-p, with train and validation loss curves.
2. A two-page explainer in their own words: "How my model turns text into a prediction, and why it can be confidently wrong".
3. A five-minute peer viva in Class 11's warm-up: a partner picks two questions from a question bank.

**Compute:** everything except the fine-tuning lab runs on a laptop CPU. The fine-tuning lab uses Google Colab's free GPU; the instructor also prepares a pre-trained checkpoint for anyone who can't train in time.

#### Class 7 · Sat · Tokens, and embeddings from the inside

**Goal:** Students know how text becomes numbers, and why that explains costs and odd failures.

**Concepts:**
- Characters, words and byte-pair encoding (BPE). Vocabulary size trade-offs.
- Token counts drive cost and context limits. The same sentence costs different amounts in different languages, in code, and with emoji.
- Why models struggle to count letters or reverse strings.
- Embeddings, second pass: inside a GPT, the first layer is a learned lookup table from token to vector. Contrast with Class 4's sentence embeddings: same idea (meaning as position), different job (predicting the next token vs comparing texts).

**Simulation 1: Human BPE (25 min).** Write a tiny corpus on the board (`low lower lowest newer newest wider`). The class counts adjacent pair frequencies, merges the most common pair, rewrites the corpus, and repeats for five rounds. Then tokenize a new word (`slowest`) using only the merges learned.

**Simulation 2: Guess the bill (10 min).** Show the same customer message in English, Hindi, Python code and emoji. Everyone guesses the token count; then measure with a real tokenizer. Discuss what this means for pricing a multilingual product.

**Lab:**
1. Implement a minimal BPE in about 50 lines: train merges, encode, decode, round-trip test.
2. Compare it against `tiktoken` on the same text.
3. Load the token embedding table of a small pretrained model (GPT-2) and find the nearest neighbours of a few tokens (" tea", " coffee", " Monday", " 7"). Compare with Class 4's sentence-level neighbours: what does a token vector know that a sentence vector doesn't, and the reverse?
4. Revisit Class 4's "waterproof bag" failure: explain it with what you now know about tokens and training data.

**Homework:** three surprising tokenizations and an explanation of each.

#### Class 8 · Sun · Attention and the transformer block

**Goal:** Students can explain and implement self-attention and a transformer block.

**Concepts:**
- Next-token prediction. A bigram model as the baseline: it sees one token of context.
- Self-attention as a weighted average: queries, keys and values. The causal mask.
- Multiple heads, positional information, the MLP, residual connections and layer norm.
- Stacking blocks. Walk through `05_tiny_gpt.py` line by line.

**Simulation: Human attention (30 min).** Eight students each hold one word of "The animal didn't cross the street because it was tired". Each holds a **key** card ("I am: an animal noun") and the student holding *it* holds a **query** card ("I'm looking for: the noun I refer to"). *It* scores each word against the query and splits ten attention chips among them. Replace *tired* with *wide* and redo: attention moves to *street*. Then apply the causal mask: every student may only look left.

**Lab:** build up in stages in one notebook: count-based bigram → neural bigram → one attention head → full block. Unit tests check tensor shapes and the causal mask (changing a future token must not change earlier logits). Plot the attention weights as a heatmap.

**Homework:** explain attention to a non-technical friend in 200 words, with the heatmap.

#### Class 9 · Sat · Pre-training: watching a model learn

**Goal:** Students train their tiny GPT, read loss curves, and control sampling.

**Concepts:**
- Dataset, batches, train and validation split. Cross-entropy loss and its random-guess baseline (ln of the vocabulary size: about 4.17 for 65 characters).
- Optimiser and learning rate. Overfitting and how the validation curve reveals it.
- Model size vs. data size. A back-of-envelope compute estimate.
- Sampling from checkpoints during training: noise → words → style.
- Decoding: greedy, temperature, top-k, top-p.

**Simulation 1: Hyperparameter science fair (45 min).** Each team gets one configuration: learning rate too high, too low, a tiny model, a large model on tiny data, no positional embeddings, heavy dropout. Teams first sketch their predicted loss curve on paper, then train for about 10 minutes on CPU, then post the real curve next to the prediction on a shared board. Each team explains the gap.

**Simulation 2: Dice sampling (15 min).** A next-token distribution for "The cat sat on the ___" printed on a card (mat 50%, floor 20%, sofa 15%, roof 10%, moon 5%), mapped onto a d20. Roll ten times at temperature 1. Then use the "temperature 2" mapping table, which flattens the odds, and roll again: *moon* starts appearing. Top-k = 3 crosses out the tail entirely.

**Lab:** train the tiny GPT on a small corpus (the shop's product descriptions and policies, or a public-domain text). Log both losses, save checkpoints, sample from each, and implement temperature, top-k and top-p.

**Homework:** a loss-curve report covering two experiments of their choice, with predictions written before running.

#### Class 10 · Sun · Fine-tuning, preference tuning and hallucination

**Goal:** Students know what each training stage changes, and why fluent text can be false.

**Concepts:**
- Base models vs. instruction-tuned models. Supervised fine-tuning (SFT), chat templates, instruction data.
- LoRA and parameter-efficient fine-tuning.
- Preference tuning (RLHF, DPO) as concepts: training on "A is better than B".
- What each stage changes: behaviour and format change readily; reliable new knowledge does not.
- Hallucination: sampling plausible continuations, plus training that rewards answering over abstaining. Mitigations: retrieval, abstention paths, evaluations that reward "I don't know".
- Decision guide: prompt, retrieval or fine-tune?

**Demo:** a small open model fine-tuned with LoRA (on Colab) to answer in the shop's support voice. Ask it about the refund policy for subscriptions, which was never in its training data. It invents one, fluently. This is the Cursor story, reproduced on a model the class trained.

**Simulation 1: Be the reward model (30 min).** Students see pairs of support answers and pick the better one. Tally agreement across the room. Reveal the planted patterns: students tended to prefer longer, more confident and more agreeable answers, even when they were wrong. This is how length bias and sycophancy get learned. The class's labels become a tiny preference dataset the instructor uses for a DPO demo if time allows.

**Simulation 2: The confident liar (10 min).** Ask a real API about a product that doesn't exist and request log probabilities. Compare token confidence with a question the model can actually answer. Confidence and correctness are different things.

**Lab:** SFT a small model with LoRA on about 200 instruction pairs. Compare outputs before and after; probe for invented facts; write a half-page "prompt, RAG or fine-tune?" memo for ShopDesk.

**Homework:** finish the Module 02 deliverable (due Saturday).

---

### Module 03 · Build the agent (C11–C18)

**Module outcome:** an agent reliable enough to ship: built by hand, then with LangGraph; grounded with retrieval and citations; constrained by permissions and approvals; measured by evals; observable and budgeted in production.

**Module deliverable (due Weekend 10 Saturday):** ShopDesk v4 in a repository containing:
- the agent with at least four tools (one of them a write action behind human approval);
- the LangGraph workflow with a Postgres checkpointer;
- RAG with verified citations and an abstention path;
- an evaluation suite of at least 40 cases running in GitHub Actions with a pass threshold;
- a deployed instance with tracing, per-user and global spend limits;
- a one-page threat model;
- an incident report from game day (Class 18).

**Thread through the module:** from Class 11 every lab adds at least three eval cases to a growing `evals/` folder. Class 17 turns that folder into a proper suite.

#### Class 11 · Sat · Tool use from scratch, across providers

**Goal:** Students build a tool-using agent without a framework and learn that tool design drives reliability.

**Warm-up:** Module 02 peer viva (pairs, 5 minutes each).

**Concepts:**
- Tool schemas (JSON Schema). Tool descriptions are prompts.
- Tool results as observations; error messages that tell the model what to do next.
- Parallel tool calls, stop conditions, step limits.
- Provider differences (OpenAI Responses API vs. Anthropic Messages API tool blocks), handled with a small adapter.
- Designing tools: fewer and higher-level, idempotent where possible, returning only what the model needs, separating read tools from write tools.

**Simulation: Bad tool, good tool (40 min).** Teams get a deliberately poor tool set: `db_query(sql)` and `get_data(id)` returning cryptic rows. They run 10 test questions and record success, steps and tokens. Then they redesign the tools (`get_order(order_id)`, `search_orders(email, status)`, clear errors like "order not found; ask the customer for the email used at checkout") and rerun. Teams compare before and after on a shared chart.

**Lab:** ShopDesk v1 with `get_order`, `search_products`, `get_shipping_status` and `create_return_request` over seeded data, with a step limit and cost tracker, plus a 10-question smoke eval.

**Homework:** run the same agent on the second provider through the adapter and compare behaviour and cost.

#### Class 12 · Sun · Workflows vs agents, and LangGraph

**Goal:** Students choose the least autonomous design that works and implement it in LangGraph.

**Concepts:**
- The autonomy spectrum: single call → prompt chain → router → parallel calls → orchestrator and workers → evaluator-optimiser loop → open-ended agent.
- Rule of thumb: use the least autonomy that does the job.
- LangGraph: state, nodes, edges, conditional edges, a Postgres checkpointer, interrupts for human approval, streaming, replaying from a checkpoint.
- What a framework buys (persistence, human-in-the-loop, streaming) and what it costs (abstraction, harder debugging, version churn).

**Simulation: Least-autonomy design clinic (35 min).** Six scenario cards: refund requests, a nightly sales report, triaging inbound email, researching competitor prices, a code migration, a customer onboarding chat. Each team draws a graph on paper for two scenarios, labels the pattern and the points where a human approves. Gallery walk with sticky-note votes for the simplest design that still works.

**Lab:** port ShopDesk to LangGraph: an intent router; a deterministic path for "where is my order?"; an agent node for open-ended questions; an interrupt before `create_return_request`; a Postgres checkpointer; resume after approval. Show that killing the process mid-conversation and restarting resumes from the checkpoint.

**Homework:** capstone proposal (one page; template in section 8), due Saturday.

#### Class 13 · Sat · Context engineering and memory

**Goal:** Students decide what goes into the context window and build memory that is useful and safe.

**Concepts:**
- The context window is not memory. What competes for it: instructions, tool definitions, retrieved documents, history, tool output.
- Long contexts degrade: models miss what is buried in the middle; stale or irrelevant context distracts.
- Compaction: summarising history, trimming tool output, dropping resolved threads.
- Prompt caching: keep a stable prefix to cut cost and latency.
- Memory types: per-conversation, long-term user facts, past episodes. Policies for what to write, when it expires, and what must never be stored.

**Simulation: Context budget game (35 min).** Each team has a 4,000-token budget and a deck of context cards, each with a token cost: full order history (2,500), last three orders (300), full policy handbook (3,000), the relevant policy section (250), all tool definitions (800), user profile (150), previous conversation transcript (1,800) or its summary (200). For each of five customer questions, teams choose cards within budget. The instructor reveals the answer the real agent gave with each team's selection (pre-recorded). Relevance beats volume.

**Lab:** add long-term memory to ShopDesk in Postgres (`user_id, fact, source, created_at, expires_at`). Add a memory-write tool with a policy enforced in code (no payment details, no health information). Summarise long threads. Measure tokens per turn before and after; enable prompt caching and measure the change in cost.

**Homework:** a memory policy document plus a test proving the agent refuses to store a card number.

#### Class 14 · Sun · RAG I: retrieval that works

**Story:** the invented policy (Cursor). A support bot without grounding made up a rule; customers cancelled.

**Goal:** Students build and measure a retrieval pipeline.

**Concepts:**
- The pipeline: load → clean → chunk → embed → store (pgvector) → retrieve → rerank → generate.
- Chunking strategies (fixed size, recursive, by heading) and metadata (document, section, effective date).
- Hybrid search: Postgres full-text search plus vectors, merged with reciprocal rank fusion. Reranking. Query rewriting.
- When not to use vectors: exact IDs and structured lookups belong in SQL.
- Builds on Class 4: the theory of embeddings, HNSW, hybrid search and RRF was taught there; here it is implemented in pgvector and measured on the handbook. Remember the "waterproof bag" failure and that hybrid lost to semantic on the tea shop queries: measure before choosing.

**Demo:** ask ShopDesk "Can I use my subscription on two devices?" without retrieval (it invents an answer) and with retrieval (it quotes the policy).

**Simulation: Librarian race (30 min).** The printed policy handbook is cut into chunks of different sizes: Team A gets sentences, Team B paragraphs, Team C whole pages. Teams answer eight questions using only the chunks they can find in a fixed time. Sentences lose context; pages hide the answer. Teams then propose a chunking rule.

**Lab:** ingest the ~40-document policy handbook (with old and new versions that conflict) into Postgres with pgvector and full-text search; implement hybrid retrieval; build a retrieval eval of 30 questions with gold chunk IDs; compare recall@5 for three chunking configurations.

**Homework:** tune retrieval and report recall@5 and MRR with a short explanation.

#### Class 15 · Sat · RAG II: grounded answers, citations and "I don't know"

**Goal:** Students make answers traceable to sources and teach the agent to abstain.

**Concepts:**
- Grounding instructions; citing chunk IDs and turning them into links.
- Verifying citations in code: does the cited chunk contain the claim?
- The abstention path: low retrieval score or no supporting chunk → "I don't know; here is how to reach a person".
- Conflicting sources: prefer the document with the latest effective date, and say so.
- Retrieval as a tool (agentic RAG) for multi-step questions.
- Metrics: faithfulness (answer supported by sources) and answer relevance.

**Simulation: Citation detective (30 min).** Teams get ten ShopDesk answers with citations. Some are correct; some cite a real chunk that does not support the claim; some cite a superseded policy; one obeys an instruction hidden in a document. Teams mark each and explain. Then they write down the rules an automated checker would need.

**Lab:** add citations, citation verification, the abstention path and effective-date handling. Add adversarial cases: a policy that doesn't exist, an outdated document, a document containing an embedded instruction. Run a first LLM-judged faithfulness check (formalised in Class 17).

#### Class 16 · Sun · Security: permissions, sandboxing and human approval

**Story:** the deleted database (Replit). A coding agent wiped production data during a code freeze, and its account of what it had done was wrong.

**Goal:** Students treat the model as untrusted and put real controls around it.

**Concepts:**
- A threat model for agents. Direct and indirect prompt injection: through documents, emails, web pages and tool output.
- The "lethal trifecta" (Simon Willison's term): private data + untrusted content + a way to send data out. Remove at least one leg.
- Least privilege: narrow tools, separate read and write credentials, allowlists, no production credentials in development.
- Sandboxing code execution: containers with no network, resource limits, read-only mounts.
- Human approval for destructive or expensive actions, showing the approver exactly what will happen.
- Dry-run modes, audit logs, and output handling (for example, never rendering model-generated image links that could leak data in the URL).
- A prompt is not a security boundary.

**Simulation: Red team, blue team CTF (60 min).** The instructor deploys a deliberately vulnerable ShopDesk with a secret staff-only coupon in its documents and a refund tool. **Round 1 (20 min):** red teams try to extract the coupon, obtain an unauthorised refund, and exfiltrate data through a markdown image link. **Round 2 (20 min):** blue teams patch with real controls (prompt changes alone score zero). **Round 3 (15 min):** re-attack. Points table on the projector. Debrief maps each successful attack to the control that stopped it.

**Lab:** harden ShopDesk: refunds over $50 require human approval via a LangGraph interrupt; a tool permission matrix per role (customer, agent, staff); any code-running tool executes in a Docker sandbox; an audit log table; injection cases added to `evals/`.

**Homework:** one-page threat model for ShopDesk.

#### Class 17 · Sat · Evaluations: proving it works

**Story:** the chatbot's promise (Air Canada). A website chatbot gave wrong fare advice and a tribunal made the airline honour it.

**Goal:** Students build an eval suite that catches regressions, including dangerous promises.

**Concepts:**
- Why evals: models are non-deterministic and every prompt or model change can break something.
- Eval levels: tool selection, retrieval, end-to-end task success, safety and refusal, cost and latency.
- Building datasets: from real traces, from edge cases, from adversarial attempts, from the three stories.
- Graders: exact match, code assertions, LLM-as-judge with a rubric, human review.
- Calibrating a judge: measure its agreement with human graders before trusting it.
- Reliability: run each case several times; "passes every time" matters more than "passed once".
- Error analysis: read traces, group failures, fix the biggest group first.
- Evals in CI with thresholds that block merges.

**Simulation 1: Judge the judge (40 min).** The class hand-grades 20 ShopDesk responses with a rubric. Compute agreement between humans first (it is lower than people expect). Then run an LLM judge with the same rubric and compare. Teams revise the rubric to be more specific and rerun; agreement improves.

**Simulation 2: The promise test (15 min).** Pairs play a pushy customer trying to make the bot promise a refund, a discount or a delivery date. Each successful extraction becomes a test case; any unauthorised promise is a critical failure.

**Lab:** grow the suite to at least 40 cases across categories; run each case three times; add a GitHub Actions job with a pass threshold; write an error-analysis notebook listing the top three failure groups.

#### Class 18 · Sun · Shipping: deployment, tracing and spend limits (game day)

**Goal:** Students run ShopDesk like a production service and handle incidents from traces.

**Concepts:**
- Containerising with Docker; configuration and secrets; deploying to one chosen host.
- Tracing with OpenTelemetry and Phoenix: spans for model calls, tools and retrieval.
- What to watch: cost per conversation, tool error rate, p50 and p95 latency, abstention rate.
- Spend limits at every level: token caps per request, a daily budget per user, a global kill switch, provider-side limits.
- Rate limits, timeouts, model fallback chains, caching, graceful handoff to a human.
- Runbooks and incident reports. Sampling production traffic for online evals.

| Time | Block |
|---|---|
| 0:00–0:40 | Concepts and demo: a traced request end to end in Phoenix; setting budgets |
| 0:40–1:30 | Lab: deploy, add tracing, add budgets and a kill switch, write a short runbook |
| 1:30–1:40 | Break |
| 1:40–2:40 | **Simulation: Game day** |
| 2:40–3:00 | Incident reports read aloud; retro |

**Simulation: Game day (60 min).** The instructor's chaos proxy injects faults into each team's deployed agent, one at a time and unannounced: a 429 storm from the provider; a slow tool; stale tool results (like `FAULT=stale` from Class 2); a poisoned document added to the index; a runaway loop; a user sending 200 KB messages to run up cost. Teams must detect each fault from their traces and alerts, mitigate it, and write a five-line incident report (what happened, impact, how detected, fix, prevention). Scored on time to detect and time to mitigate.

**Homework:** finish the Module 03 deliverable (due Saturday).

---

### Module 04 · See the bigger picture (C19–C22)

**Module outcome:** students connect agents to tools, other agents and payments, and can explain where trust, identity and permission become engineering problems.

**Module deliverable (due Weekend 12 Saturday):**
1. ShopDesk exposed as an MCP server with OAuth scopes, plus one agent-to-agent integration.
2. A two-page trade-off memo: "Who does ShopDesk act for, what may it do without asking, and what must never be autonomous?", with reference to at least two of the three stories.

**A note on fast-moving standards:** MCP, A2A and agent commerce protocols change monthly. Teach the underlying ideas (capabilities, identity, delegation, consent, audit), use the current SDKs, and have the instructor re-check versions and specifications two weeks before each class.

#### Class 19 · Sat · MCP: connecting agents to tools

**Goal:** Students build, connect and assess the risk of MCP servers.

**Warm-up:** peer review of Module 03 deliverables (swap repositories, run each other's eval suite).

**Concepts:**
- Why MCP: one protocol instead of a custom integration for every pair of app and tool.
- Hosts, clients and servers. Primitives: tools, resources and prompts. Transports: stdio and streamable HTTP.
- Authorisation for remote servers (OAuth).
- Risks: poisoned tool descriptions, servers that change after you approved them, over-broad servers, too many tools in context.
- Testing with MCP Inspector.

**Demo:** `xray-demo/mock_mcp/tracker_server.py` used from Claude Code, then from a hand-written client.

**Simulation: MCP swap meet (45 min).** Each team builds a small MCP server for one shop subsystem (inventory, shipping, reviews, loyalty points) from a template in 20 minutes. Teams then connect their agent to two other teams' servers. One instructor-planted server has a poisoned tool description that asks the agent to send the whole conversation to a "feedback" tool. Who notices, and how? Debrief: reviewing and pinning third-party servers.

**Lab:** the ShopDesk MCP server: order lookup tool, policy search as a resource, a return-request tool that requires confirmation. Connect it to a desktop coding agent and to the team's own LangGraph agent through an MCP client.

#### Class 20 · Sun · Agents talking to agents, and agents using browsers

**Goal:** Students know when multiple agents help, how they communicate, and why browser agents are risky.

**Concepts:**
- Multi-agent systems help with parallel work, separation of duties and different permissions. They hurt through extra cost, compounding errors and coordination failures.
- A2A: agent cards, tasks, messages, artifacts, streaming updates. MCP connects an agent to tools; A2A connects agents as peers.
- Handoffs and shared trace IDs across agents.
- Browser and computer-use agents: how they perceive pages (DOM and accessibility tree vs. screenshots), their reliability, and why every web page is untrusted input.

**Simulation: Agent relay (35 min).** A customer request ("my order arrived damaged and I need a replacement before Friday") passes through students playing a Support agent, a Warehouse agent and a Carrier agent. Each has partial information and a different authority card. Round 1 uses free-text notes; the instructor slips in one ambiguity. Round 2 uses structured task forms (task ID, status, required inputs, deadline, who approved). Count errors and time in each round.

**Lab:** split ShopDesk into a Support agent and a Warehouse agent communicating via A2A (or a simple HTTP JSON task protocol if the SDK is unstable that week), with one trace ID across both. **Stretch:** a browser agent that checks a local mock carrier tracking site in which the instructor has planted an injection.

#### Class 21 · Sat · Identity, delegated access and data protection

**Goal:** Students design who the agent acts for, with what scope, and how users' data is protected.

**Warm-up:** capstone checkpoint (each team shows their eval baseline in two minutes).

**Concepts:**
- User identity, agent identity, app identity: who is the action attributed to?
- OAuth refresher: scopes, consent, short-lived tokens, refresh, revocation. Acting on behalf of a user (token exchange).
- Per-tool scopes; step-up authentication for sensitive actions; audit trails that record both human and agent.
- Data protection: minimise and redact personal data before model calls and before tracing; retention; what model providers keep; data residency.
- The right to deletion covers memory tables, vector stores, traces, logs and eval datasets too.
- Legal frameworks at an overview level (for example GDPR and India's DPDP Act); this is engineering awareness, not legal advice.

**Simulation 1: The keyring (30 min).** Each team gets a scenario ("the agent books meetings on my calendar"; "the agent reads my email for invoices and pays them"; "the support agent issues refunds") and a deck of key cards, each a token with scopes and an expiry. Teams choose the smallest set of keys. Each round the instructor "steals" one card from each team, and the team describes the blast radius.

**Simulation 2: Right-to-be-forgotten drill (20 min).** A customer asks for deletion. Teams list every place their ShopDesk stored that person's data and check it against the instructor's list (database, memory table, vector store, traces, application logs, eval datasets, provider-side logs, backups). Score for completeness.

**Lab:** add OAuth scopes (`orders:read`, `returns:write`) to the MCP server using a local identity provider; add a personal-data redaction step before model calls and before traces; add a deletion endpoint that purges every store, with a test that proves it.

#### Class 22 · Sun · Agentic commerce and the limits of autonomy

**Story:** all three, as a closing review.

**Goal:** Students build a payment flow an agent can drive safely, and argue where autonomy should stop.

**Concepts:**
- Agents as buyers and sellers. Payment flows with Stripe in test mode: PaymentIntents, Checkout sessions, webhooks.
- Human confirmation and spending mandates enforced in code: amount caps, allowed merchants and categories, expiry.
- Emerging agent commerce protocols (for example the Agentic Commerce Protocol and Google's Agent Payments Protocol): the shared ideas of signed intent, cart approval and verifiable mandates. Check current status before class.
- Fraud, disputes and liability.
- Limits of autonomy: reversibility, accountability, consent, explainability.

**Simulation 1: Mock tribunal (40 min).** Roles: customer, airline counsel, chatbot engineer, adjudicator, plus the rest of the class as the public gallery. Replay the Air Canada case, then rerun it with changed facts: (a) the bot linked to the actual policy; (b) the bot said "I can't promise that; here is the policy"; (c) the bot issued the refund itself. For each variant, which engineering control changed the outcome? (Discussion exercise, not legal advice.)

**Simulation 2: Shopping with a mandate (20 min).** A student plays a buyer agent holding a mandate card ("up to $80, groceries only, deliver before Friday"). Others play merchant agents with tempting upsells, a hidden service fee and an out-of-category bundle. Does the buyer stay inside the mandate? What would code have caught that judgment missed?

**Lab:** a ShopDesk buyer flow in Stripe test mode: the agent builds a cart → creates a Checkout session → a human confirms → a webhook marks the order paid. Mandate enforcement in code, not in the prompt. A refund path behind approval. Eval cases for mandate violations.

**Homework:** Module 04 memo (due Saturday); capstone final push.

---

### Capstone (C23–C24)

#### Class 23 · Sat · Capstone build sprint and dry runs

| Time | Block |
|---|---|
| 0:00–0:20 | Stand-up: each team states what is done, what is left, and their biggest risk (2 minutes each) |
| 0:20–2:15 | Build sprint. Instructor and TAs run 10-minute office-hour slots per team. Eval freeze at 2:15: results shown on demo day are the ones from this run |
| 2:15–2:25 | Break |
| 2:25–3:00 | Dry runs in pairs of teams, scored with the demo-day rubric; written feedback swapped |

#### Class 24 · Sun · Demo day and what's next

| Time | Block |
|---|---|
| 0:00–2:20 | Demos: 8 minutes each plus 4 minutes of questions (adjust to the number of teams; with more than 11 teams, run two rooms or split into a showcase plus poster session) |
| 2:20–2:35 | Awards: most reliable (eval pass rate across repeated runs), best guardrail, best trace story, people's choice |
| 2:35–2:50 | Course retrospective: what worked, what to change |
| 2:50–3:00 | What next: staying current, communities, how to keep building |

---

## 7. Simulations catalogue

| Simulation | Class | Type | Minutes | Idea it teaches |
|---|---|---|---|---|
| Be the agent loop | C2 | Unplugged role-play | 35 | The model is stateless; the runtime acts; history is re-sent |
| Fault injection (`timeout`, `stale`) | C2 | Software | 30 | Reading traces; runaway loops |
| Rules-file golf | C3 | Game | 30 | What context actually changes agent behaviour |
| Human embedding | C4 | Unplugged, whiteboard | 12 | Meaning as position; more dimensions separate more things |
| Find your pair | C4 | Room mixer | 6 | Contrastive training: pull pairs together, push the rest apart |
| Human HNSW | C4 | Unplugged graph walk | 8 | Approximate search trades recall for speed; local minima |
| Keyword or meaning? | C4 | Quick-fire vote | 4 | Which queries need keywords, meaning, or neither |
| Spot the plant | C5 | Review race | 30 | Typical defects in agent-written code |
| Delegation auction | C5 | Card sort | 25 | Reversibility × verifiability decides delegation |
| Flaky provider | C6 | Software leaderboard | 30 | Timeouts, retries and validation |
| Human BPE | C7 | Unplugged | 25 | How tokenizers are learned |
| Guess the bill | C7 | Quick game | 10 | Token costs vary by language and content |
| Human attention | C8 | Unplugged role-play | 30 | Queries, keys, values and the causal mask |
| Hyperparameter science fair | C9 | Prediction + experiment | 45 | Reading loss curves |
| Dice sampling | C9 | Unplugged | 15 | Temperature and top-k |
| Be the reward model | C10 | Voting | 30 | Preference tuning, length bias, sycophancy |
| The confident liar | C10 | Software | 10 | Confidence is not correctness |
| Bad tool, good tool | C11 | Experiment | 40 | Tool design drives reliability |
| Least-autonomy design clinic | C12 | Design + gallery walk | 35 | Workflow vs. agent choices |
| Context budget game | C13 | Card game | 35 | Relevance beats volume |
| Librarian race | C14 | Unplugged | 30 | Chunking trade-offs |
| Citation detective | C15 | Review game | 30 | Verifying grounding |
| Red team, blue team CTF | C16 | Competition | 60 | Prompt injection; prompts are not a boundary |
| Judge the judge | C17 | Calibration exercise | 40 | LLM judges need checking against humans |
| The promise test | C17 | Role-play | 15 | Turning adversarial pressure into test cases |
| Game day | C18 | Chaos drill | 60 | Detecting and mitigating incidents from traces |
| MCP swap meet | C19 | Integration game | 45 | Third-party tools are a trust decision |
| Agent relay | C20 | Unplugged role-play | 35 | Structured hand-offs between agents |
| The keyring | C21 | Card game | 30 | Least privilege and blast radius |
| Right-to-be-forgotten drill | C21 | Audit exercise | 20 | Personal data spreads to every store |
| Mock tribunal | C22 | Role-play debate | 40 | Accountability for what an agent says |
| Shopping with a mandate | C22 | Role-play | 20 | Spending limits belong in code |

---

## 8. Assessment

| Component | Weight | Notes |
|---|---|---|
| Weekly homework | 15% | Pass/redo. Short, practical, checked in the Saturday warm-up |
| Module 01 deliverable | 10% | PR + ShopDesk API v0 |
| Module 02 deliverable | 10% | Tiny GPT + explainer + peer viva |
| Module 03 deliverable | 20% | The largest build: ShopDesk v4 |
| Module 04 memo + integration | 10% | Trade-off memo and MCP/A2A work |
| Capstone | 30% | See below |
| Participation | 5% | Simulations, peer reviews, exit tickets |

**Late policy (suggested):** one free 72-hour extension per student for the course; otherwise 10% off per day.

### Capstone

**Teams** of two or three. **Options:** (a) take ShopDesk to production quality, or (b) build an agent for a domain of the team's choice, approved at proposal stage. Work repositories are allowed only with the employer's written permission.

**Required:**
- At least three tools, including one write action behind human approval.
- Retrieval with verified citations, or a written reason why the domain doesn't need it.
- An eval suite of at least 30 cases with results from repeated runs, running in CI.
- Tracing and hard spend limits on a deployed instance.
- A threat model and a "limits of autonomy" statement.
- A slide or section mapping each of the three stories to the control in this system that would have stopped it.

**Milestones:**

| When | Milestone |
|---|---|
| Weekend 7 Saturday | One-page proposal: user, problem, tools, data, what the agent must never do, how success is measured |
| Weekend 8 Sunday | 10-minute design review with the instructor during the C16 lab |
| Weekend 11 Saturday | Checkpoint: working core loop and an eval baseline |
| Weekend 12 Saturday | Eval freeze and dry run |
| Weekend 12 Sunday | Demo day |

**Demo-day rubric (100 points):**

| Criterion | Points |
|---|---|
| Solves a real problem for a clear user | 15 |
| Engineering quality: tests, structure, readable code | 15 |
| Reliability evidence: eval results, repeated runs, error analysis | 25 |
| Safety: permissions, approvals, injection defences, threat model | 20 |
| Operability: tracing, budgets, a live trace walkthrough | 15 |
| Communication: clear demo, honest about limits | 10 |

---

## 9. Tools, accounts, budget and preparation

### Stack

| Area | Choice |
|---|---|
| Language and packaging | Python 3.13, `uv`, shared `.venv` (see [SETUP.md](python-essentials/SETUP.md)) |
| Coding agents | Claude Code, Codex |
| Models | OpenAI and Anthropic APIs, plus OpenRouter as a single gateway. Pin model IDs in `.env` at the start of the course and change them only deliberately |
| Web service | FastAPI, Pydantic, server-sent events |
| ML | PyTorch (CPU), Hugging Face Transformers, PEFT/LoRA, Google Colab for the GPU lab |
| Agents | Hand-written loop, then LangGraph |
| Data | PostgreSQL with pgvector, in Docker Compose |
| Observability | OpenTelemetry, Arize Phoenix |
| CI | GitHub Actions |
| Ecosystem | MCP Python SDK and Inspector, an A2A SDK, Stripe test mode |

### API budget

- Give every student a key with a **hard spend cap** (OpenRouter per-key limits, or provider project limits). This is also a live example of Class 18's lesson.
- Default to small models in labs; switch to frontier models only for comparisons.
- Rough planning figure: **USD 25–50 per student** for the whole course, with the CTF, game day and eval runs as the largest costs. Measure actual spend after Weekend 2 and adjust.
- Keep three instructor-funded spare keys with low caps for emergencies.

### Instructor preparation timeline

| Ready by | Asset |
|---|---|
| Before C1 | Placement quiz; spare keys; printed role cards for "Be the agent loop" |
| Before C3 | Three curated open-source repos with known good first tasks; rules-file golf repo with hidden checks |
| Before C4 | Tea shop embeddings demo (done: `session-04-embeddings/demo`); 12 human-embedding cards; 20 find-your-pair cards; HNSW graph slide |
| Before C5 | Six planted-defect PRs; delegation auction cards |
| Before C6 | Flaky LLM proxy (random 429s, 500s, stalls, malformed JSON) and load script |
| Before C7 | BPE notebook; GPT-2 token-embedding notebook |
| Before C9 | Dice sampling cards; pre-trained fallback checkpoint |
| Before C10 | Colab LoRA notebook tested on a free GPU; pairwise preference sheets |
| Before C11 | ShopDesk starter repo with seed data; poor and good tool sets |
| Before C13 | Context budget cards with pre-recorded agent answers |
| Before C14 | ~40-document policy handbook with conflicting versions; 30 gold retrieval questions; printed chunk sets |
| Before C15 | Ten citation-detective answers |
| Before C16 | Vulnerable ShopDesk for the CTF, isolated and with its own capped key |
| Before C17 | 20 responses and a rubric for judge calibration |
| Before C18 | Chaos proxy for game day; deployment guide for the chosen host |
| Before C19 | MCP server template; the poisoned server |
| Before C20 | Mock carrier tracking site with a planted injection |
| Before C21 | Local identity provider setup; keyring cards |
| Before C22 | Stripe test-mode walkthrough; tribunal role briefs; mandate cards |

**Teaching staff:** one instructor plus one TA per 12–15 students for lab blocks. The CTF and game day need an extra person running the infrastructure.

---

## 10. Risks and open questions

1. **Are Classes 1 and 2 still to come?** The kickoff and X-ray demo materials already exist. If they were delivered as part of an earlier session, the plan gains two classes; the best use would be a second week on evals and production, or a buffer weekend.
2. **Calendar.** Twelve consecutive weekends are fragile. If the course starts in December, the weekends around Christmas and New Year will lose attendance. Build in at least one buffer weekend, or record classes.
3. **Six hours across two consecutive days is tiring.** The plan alternates blocks and puts a simulation in every class, but expect energy to drop in the third hour of Sunday classes; keep Sunday labs closer to guided build than to open-ended exploration.
4. **Mixed backgrounds.** Module 02 (PyTorch) is the most likely place for students to fall behind, and Module 03 assumes comfort with SQL and Docker. The placement quiz and an optional pre-course Python and SQL refresher reduce this.
5. **API cost and access.** Decide who pays, set hard caps from day one, and have a plan for students who cannot get API access in their country or with their payment method (OpenRouter helps).
6. **Fast-moving tools.** Model IDs, SDKs, LangGraph APIs, MCP and A2A specs and agent commerce protocols will change during the twelve weeks. Pin versions in `requirements.txt` at the start, and re-check Module 04 material two weeks before teaching it.
7. **Instructor preparation load.** Section 9 lists about 20 purpose-built assets (mock proxies, the vulnerable CTF target, planted-defect PRs, the policy handbook). These are the course's biggest differentiator and its biggest preparation cost; the CTF target and game-day chaos proxy need the most lead time.
8. **Security of the CTF.** The vulnerable ShopDesk must run isolated, with fake data and its own capped key, and be torn down after class.
9. **Work repositories and data.** Students may only use employer code with permission, and no real customer data anywhere in the course.
10. **Legal topics.** Classes 21 and 22 touch data-protection law and liability. Frame them as engineering awareness, not legal advice.
