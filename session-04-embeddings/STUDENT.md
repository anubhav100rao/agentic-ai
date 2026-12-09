# Class 4 · Meaning as geometry: embeddings and semantic search

A customer types "something to keep my coffee hot on the way to work". The product they want is
described as "vacuum-sealed stainless steel… drinks stay steaming for six hours". Not one word in
common. Today: how a computer finds it anyway, and why the same method ranks a bag that is
*not* waterproof first for "waterproof bag".

No laptop needed in class. We come back to these ideas in Class 7 (embeddings inside a language
model) and Classes 14–15 (building retrieval for ShopDesk).

## The ideas, in one page

1. **Keyword search** matches words. It's exact, fast and explainable, and it fails whenever the
   customer and the catalogue use different words (the vocabulary problem). BM25 ranks results
   by how often a word appears, how rare it is, and how long the document is. Because it sees
   only a bag of words, it also misses meanings of the same word ("bag" for a laptop vs a tea
   bag), negation ("without caffeine" finds caffeinated tea), word order, misspellings and
   number ranges, and returns nothing when no word overlaps. The classic patches (synonym lists,
   stemming, spelling correction, phrase search, learning to rank) each fix one case and bring a
   new problem. BM25 is **not** obsolete: it's still the best tool for exact IDs, names and rare
   words, it's explainable and cheap, and it's one half of most production search systems.
2. **A vector** is a list of numbers: a point, or an arrow from zero. One number on its own means
   little; what matters is how vectors compare. Six operations do almost all the work: add, scale,
   length, dot product, normalise and average. Stored, each number is 4 bytes, so a 768-number
   vector is 3 KB, and a catalogue is a matrix with one row per product. Brute-force search is one
   matrix multiplication (a dot product per product) and a sort.
3. **An embedding** is a vector (our demo model uses 768 numbers) that places a text in a space
   where similar meanings sit close together. Nobody designs the dimensions; a model learns them.
4. **Similarity** is measured by the angle between two vectors (cosine similarity). Our model's
   vectors have length 1, so dot product and cosine are the same number and distance ranks the
   same way. Scores are relative: unrelated texts rarely score near 0 (0.1–0.3 in our model), so
   never hard-code a threshold without measuring.
5. **Embedding models are trained contrastively:** pull matching pairs (question and answer) together,
   push everything else apart. They only learn distinctions their training forces them to make,
   which is why "cancel" and "don't cancel" score 0.80.
6. **Bi-encoders** (embedding models) are fast and run ahead of time; **cross-encoders** (rerankers)
   read query and document together and are more accurate. Production search uses both: retrieve
   100, rerank to 5.
7. **Vector indexes** (HNSW, IVF, quantization) trade a little accuracy (recall) for a lot of speed.
   A vector database is an index plus metadata, filtering and operations.
8. **Semantic search fails on** negation, numbers, exact identifiers, rare words, and questions
   with no good answer (it always returns *something*). Fixes: metadata filters, hybrid search,
   rerankers, query rewriting, thresholds.
9. **Measure, don't eyeball.** In our demo, plain hybrid search (equal say for both lists) scored
   slightly *below* semantic alone on 20 labelled queries. A hybrid that sends product IDs to BM25
   and everything else to semantic search beat both (recall@5 0.95, MRR 0.93), and BM25 alone put a
   right answer first on 11 of the 20. Each method wins somewhere; which mix is best depends on your
   queries, and you only find out by measuring.

## Words you'll hear today

| Term | Meaning |
|---|---|
| Inverted index | For each word, the list of documents that contain it |
| BM25 | The standard keyword-ranking formula |
| Vector | An ordered list of numbers; a point, or an arrow from zero |
| Length (norm) | How long the arrow is: the square root of the sum of the squares |
| Dot product | Multiply matching numbers and add; large when two vectors point the same way |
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
| MRR | Mean reciprocal rank: 1 ÷ the rank of the first relevant result, averaged |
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

For each, explain *why* in two or three sentences using today's ideas. Then add all three to
`GOLDEN` in `demo.py` with the SKUs you consider relevant, run `python demo.py eval` again, and
report how recall@5 changed for each method. Post your write-up in Slack.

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
