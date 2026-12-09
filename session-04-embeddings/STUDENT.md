# Class 4 · Meaning as geometry: embeddings and semantic search

A customer types "something to keep my coffee hot on the way to work". The product they want is
described as "vacuum-sealed stainless steel… drinks stay steaming for six hours". Not one word in
common. Today: how a computer finds it anyway, and why the same method ranks a bag that is
*not* waterproof first for "waterproof bag".

No laptop needed in class. We come back to these ideas in Class 7 (embeddings inside a language
model) and Classes 14–15 (building retrieval for ShopDesk).

## The ideas, in one page

1. **Keyword search** matches words. BM25 uses term frequency, rarity across documents and
   length normalization. The demo's plain BM25 setup can miss synonyms, negation, word order
   and misspellings. A search engine can add synonyms, phrase queries and fuzzy matching.
   Use an exact field lookup for known IDs and BM25 as a baseline for matching names or rare terms.
2. **A vector** is a list of numbers: a point, or an arrow from zero. One number on its own means
   little; what matters is how vectors compare. Six operations do almost all the work: add, scale,
   length, dot product, normalise and average. Stored, each number is 4 bytes, so a 768-number
   vector is about 3 KB of raw float32 data. The catalogue is a matrix with one row per product.
   Exact search uses a matrix–vector multiply to score every product, then keeps the top results.
3. **An embedding** is a vector (our demo model uses 768 numbers) that places a text in a space
   where similar meanings sit close together. Nobody designs the dimensions; a model learns them.
4. **Cosine similarity** measures alignment between two vectors. With unit vectors, higher dot
   product and cosine and lower Euclidean distance give the same exact ranking. Calibrate score
   thresholds on labelled examples from your own task.
5. **Contrastive training** pulls matching pairs together and pushes selected non-matches apart.
   Hard negatives are plausible wrong matches that help teach finer distinctions. Our demo's
   opposite cancellation intents score 0.80.
6. **Bi-encoders** embed query and document separately, so you can precompute catalogue vectors.
   A **cross-encoder** reads a query and candidate together. You can use one to rerank a shortlist
   and test whether it improves relevance.
7. **Approximate indexes** such as HNSW and IVF reduce the number of candidates scanned.
   Quantization reduces the bits used to represent vectors. ANN recall compares with the exact
   nearest neighbours. Relevance recall compares with human labels.
8. **Match the fix to the failure.** Use metadata filters for price, stock and verified
   restrictions. Test a reranker when a relevant result appears too low. Route policy questions
   to the support index and allow the system to abstain when no suitable result exists.
9. **Compare on labelled queries.** Equal-weight fusion scored below semantic search on the
   demo's 20 queries. Sending SKU-shaped queries to BM25 raised MRR from 0.88 to 0.93 and tied
   semantic recall@5 at 0.95. Those same queries informed the rule and weights. Use a separate
   set to confirm the result.

## Words you'll hear today

| Term | Meaning |
|---|---|
| Inverted index | For each word, the list of documents that contain it |
| BM25 | The standard keyword-ranking formula |
| Vector | An ordered list of numbers; a point, or an arrow from zero |
| Length (norm) | How long the arrow is: the square root of the sum of the squares |
| Dot product | Multiply matching numbers and add. The score depends on alignment and length. |
| Normalise | Divide a vector by its length so the length becomes 1 |
| float32 | The usual way to store one number: 4 bytes, so 768 numbers take 3 KB |
| Embedding | A vector representing a text's meaning |
| Cosine similarity | How closely two vectors point the same way, from −1 to 1 |
| Contrastive training | Learning by pulling pairs together and pushing non-pairs apart |
| Hard negative | A confusingly similar non-match used in training ("don't cancel") |
| Bi-encoder / cross-encoder | Embed separately and compare / read together and score |
| Matryoshka embedding | A vector whose first numbers carry the most meaning, so it can be cut short |
| ANN, HNSW, IVF | Approximate nearest-neighbour search; a graph index; a cluster index |
| Recall@k | Of the relevant items, the share found in the top *k* |
| MRR | Mean reciprocal rank. The demo averages 1 ÷ the first relevant rank in the top five, or 0 for a miss. |
| Hybrid search, RRF | Combining keyword and semantic results; reciprocal rank fusion |

## Homework (due before Class 5, Saturday)

### 1. Break the tea shop (about 1 hour)

```sh
uv pip install -r session-04-embeddings/demo/requirements.txt
cd session-04-embeddings/demo
python demo.py tour
python demo.py search "your own query"
python demo.py eval
```

The first new query downloads the embedding model (about 1.2 GB) once.

Find three queries:
1. one where keyword search clearly beats semantic search;
2. one where semantic clearly wins;
3. one where both fail.

For each, explain why in two or three sentences. Add cases with at least one relevant SKU to
`GOLDEN` in `demo.py` and compare all methods on the same fixed set using `python demo.py eval`.
Report the per-query outcomes and recall@5 for each method. For any query with no eligible
product, record separately whether the system returned an irrelevant result, abstained or
routed to the right source. Keep queries with empty labels out of `GOLDEN` because the evaluator
divides by the number of relevant items. Post your write-up in Slack.

### 2. Spec and failing tests for your Module 01 deliverable

Before an agent writes any code for your deliverable feature:

- **List every decision the agent would otherwise guess.** Aim for ten. For "buy two, get one free
  on tagged items": which item is free? Do different tagged products combine? Does it stack with
  coupons, and in which order? Before or after tax? How is it rounded? What happens on a refund?
- **Write the spec:** problem, scope and non-goals, examples of behaviour, edge cases, constraints.
- **Turn the risky answers into failing tests:** zero and very large quantities, interactions with
  other features, rounding, refunds or undo.
- **Lock the test folder** before handing the work to the agent (a deny rule or a hook, as in
  Class 3).

Class 5 opens with a peer review of these specs.

## Reading (optional, pick one)

- Sentence-BERT (Reimers and Gurevych, 2019): the paper that made sentence embeddings practical.
- *Matryoshka representation learning* (Kusupati et al., 2022): how to train vectors you can
  shorten.
- The HNSW paper (Malkov and Yashunin, 2016): read the introduction and look at figure 1.
