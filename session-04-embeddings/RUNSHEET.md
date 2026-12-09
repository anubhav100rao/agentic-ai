# Class 4 · Meaning as geometry

**3 hours · 10-minute break · no student laptops**

Students should be able to explain how a query becomes a vector, choose when to use exact lookup, keyword search, semantic search or a filter, and compare search methods on labelled queries.

[Open the teaching deck][deck] · [Student handout](STUDENT.md) · [Demo setup](demo/README.md)

## Before students arrive

- [ ] Open the deck in presenter view. The live class ends at slide 48. The appendix begins at slide 49.
- [ ] Open a terminal in the demo folder and rehearse the three queries for slide 30. The course environment and checked-in cache are enough for the prepared demo. For new audience queries, set up and download the model as described in the [demo README](demo/README.md).
- [ ] Run the evaluation once and leave its output handy. Slides 30 and 43–44 carry the results if the terminal fails.
- [ ] Prepare the cards listed below and bring tape or a whiteboard marker. If space is tight, run both card activities from seats.

~~~sh
# From the repository root.
cd session-04-embeddings/demo
PY=../../.venv/bin/python
"$PY" demo.py search "something to keep my coffee hot on the way to work"
"$PY" demo.py search "अदरक वाली चाय"
"$PY" demo.py search "BRW-054"
"$PY" demo.py eval
~~~

Optional rehearsals from the same directory: **pairs** for slide 22, **eval 128** for slide 28, and **vectors** for appendix slides 52–54. Each is a subcommand of **demo.py**.

## At a glance

| Elapsed | Min | Slides | What to do |
| --- | ---: | --- | --- |
| 0:00–0:12 | 12 | [1–6][opening] | Vote on the coffee query. Reveal BM25, then semantic search. Sketch the embedding map. |
| 0:12–0:30 | 18 | [7–11][keyword] | Show an inverted index, explain the BM25 score and diagnose three failures. |
| 0:30–0:48 | 18 | [12–16][vectors] | Draw a vector. Calculate the tumbler’s 0.98 cosine on the board. |
| 0:48–1:11 | 23 | [17–23][coordinates] | Run Human Embedding. Compare the real map, word order, negation and score calibration. |
| 1:11–1:30 | 19 | [24–28][training] | Run Find Your Pair. Debrief contrastive training, then choose a model. |
| 1:30–1:40 | 10 | [29][break] | Break. Bring the terminal to the foreground near the end. |
| 1:40–1:53 | 13 | [30][demo] | Predict, run and discuss three searches. |
| 1:53–2:16 | 23 | [31–37][scale] | Compare exact and approximate search. Walk the graph from A and B. Discuss filtering. |
| 2:16–2:49 | 33 | [38–46][failures] | Vote on rank 1, calculate RRF and compare fusion with routing. Match fixes to symptoms. |
| 2:49–3:00 | 11 | [47–48][close] | Briefly cover privacy, collect the exit ticket and assign homework. |

**If you are running late:** skip the context quotation on slide 20 and summarize the 128-dimension comparison in one sentence. Run Find Your Pair as a single room vote and trace the graph with one volunteer. Preserve the three demo queries, the fusion and routing comparison, and the exit ticket.

## Teaching cues

### 0:00–0:12 · Predict both rankings · slides 1–6

1. On **3**, give the room 30 seconds to choose a product for the commute query. Ask which product shares useful words with the query. Instant coffee matches *coffee* and *hot*.
2. On **4**, reveal BM25 alone. Instant coffee is #1 and the tumbler is outside the first five. Ask the room to predict where the tumbler will land under semantic search.
3. On **5**, reveal the second list. The tumbler is #2, the flask #5, and the glass cup still comes first. Ask which result a shop assistant would actually recommend and why.
4. On **6**, place the query near the tumbler on the sketch. Explain that the dots illustrate the idea. The measured plot comes later.

### 0:12–0:30 · Keyword search · slides 7–11

- **8–9.** An inverted index maps each term to documents that contain it. BM25 accounts for term frequency with diminishing returns, term rarity across the catalogue, and document length. The example index shows selected terms and example postings.
- **10–11.** Ask for a remedy before naming the failure. “Keep my drink cold” misses the tumbler description’s *chilled*. “Tea without caffeine” ranks caffeinated Assam and matcha highly. “Gift under $10” ranks the $10 card first. Try synonyms for vocabulary mismatch. Use verified caffeine metadata and a strict price filter for requirements.
- If asked how keyword systems handle typos or phrases, use appendix **50–51**. Those features change what a system retrieves. The demo uses a simple bag-of-words BM25 implementation.

### 0:30–0:48 · Vectors and cosine · slides 12–16

- Draw **[3, 2]** as a point and an arrow. Use the toy hot-drinks, food and carrying axes, then show the real tumbler coordinates learned by EmbeddingGemma.
- Work **15** on the board. The dot product is **0.63 + 0 + 0.72 = 1.35**. The squared lengths are **1.46** and **1.30**. Divide by both lengths to get **0.98**. Ask why the honey’s **0.31** is lower.
- On **16**, connect normalization to search. For unit vectors, higher dot product and cosine and lower Euclidean distance give the same exact ranking. In pgvector, **<#>** returns the negative inner product, **<=>** cosine distance, and **<->** Euclidean distance. Each sorts ascending when used to find nearest results.
- Keep the operations grid, storage and NumPy search in appendix **52–54**.

### 0:48–1:11 · Human Embedding and score calibration · slides 17–23

**Activity · 10 minutes.** Draw axes from tea to coffee and from eat or drink to use. Hand out one product card per volunteer.

| Product cards | Product cards | Product cards |
| --- | --- | --- |
| Assam tea | Espresso beans | Tea infuser ball |
| Sencha | Decaf Colombia | Moka pot |
| Chamomile | Cold brew bags | Hand grinder |
| Matcha whisk | Travel tumbler | Jute shopping bag |

Have students place cards and give a reason. Place the query **“something to brew loose leaves”** and ask which card is closest. The infuser is a plausible choice. Ask why the tumbler and jute bag might end up close on these axes, then propose a third axis that separates them. For a seated group, put four cards on the board and take suggestions from the room.

**Debrief · 13 minutes.** On **19**, show the PCA projection of all 40 catalogue items. Categories colour the plot after embedding. A two-dimensional projection can distort pairwise distances. On **21**, the two dog/man sentences average to the same vector. On **22**, the demo’s sentence encoder scores the reversed roles **0.96** and the opposite cancellation intents **0.80**. On **23**, distinguish the expected cosine of random directions (0.00) from the smallest pairwise product cosine in this catalogue (0.22). Ask what data would justify a relevance threshold.

### 1:11–1:30 · Find Your Pair and model choice · slides 24–28

**Activity · 6 minutes.** Print or cut the two columns below separately. Give half the volunteers a query and half a product. Ask them to stand next to the best match and find a plausible wrong match. For a seated group, use the three cards on slide 25 and ask students to defend their choice.

| Query card | Product card |
| --- | --- |
| Something to keep my coffee hot on the way to work | Insulated travel tumbler |
| Something to brew loose leaves | Tea infuser ball |
| Coffee I can make by adding hot water | Instant coffee granules |
| A way to boil water | Electric kettle |
| Coffee I can steep overnight | Cold brew coffee bags |
| Herbal tea with ginger | Lemon and ginger herbal tea |

**Debrief · 13 minutes.** Use the tumbler as the positive match for the commute query and instant coffee as the hard negative. Contrastive training can raise scores for labelled matches and separate confusing non-matches. The observed cancellation score alone cannot identify its training cause. On **27**, trace precomputed catalogue vectors and the query vector. The model supports task-specific input prefixes. A reranker can read a shortlisted product jointly with the query. On **28**, define recall@5 and compare 768 with 128 dimensions. On the same 20 queries, semantic recall@5 fell from **0.95** to **0.88**. Re-embed the catalogue when changing embedding spaces.

### 1:40–1:53 · Three live searches · slide 30

Ask for a prediction before each command. Run the individual searches from the preflight block, or use tour queries **1, 4 and 6**. If the terminal fails, ask the three questions aloud before advancing to slide 30.

| Query | Keyword | Semantic | Ask |
| --- | --- | --- | --- |
| Commute coffee query | Instant coffee #1 | Tumbler #2 and flask #5 | Why is the glass cup still first? |
| अदरक वाली चाय (ginger tea) | No matches | Lemon and ginger #1 | How did the model match a Hindi query to English text? |
| BRW-054 | Moka pot #1 | BRW-053 pour-over dripper #1, moka pot #2 | What would happen with a lookup in the SKU field? |

### 1:53–2:16 · Scale, graph walk and filtering · slides 31–37

- **32–33.** Each 768-dimensional float32 vector uses 3,072 raw bytes. At 100 million vectors that is about 307 GB before metadata and indexes. ANN recall@10 compares with the exact ten nearest neighbours in vector space. Finding nine gives 90%. Relevance recall uses human labels. IVF searches selected clusters. HNSW uses graph links. Quantization represents vectors with fewer bits. pgvector supports optional HNSW and IVFFlat indexes and starts with exact search.
- **34–36 · 8 minutes.** First ask which of all 15 dots is closest to the star. Then have two groups walk from A and B. Take the closest linked neighbour only when it is closer to the star. Advance to **35** to reveal Rooibos → Matcha → Sencha → Infuser → Chamomile, the exact nearest point. Advance to **36** for Espresso → Kettle → Glass cup. Kettle and Teapot are both farther from the star than Glass cup, so that walk stops early. This single-path exercise explains a failure mode of greedy traversal.
- **37.** Imagine ten in-stock results under $20. The first ten vector candidates all cost more and the first eligible product is #11. Scanning more candidates can recover eligible items. A highly selective filter can also leave few enough rows for exact search. Refer back to this when adding filters to ShopDesk in Class 14.

### 2:16–2:49 · Diagnose, combine and measure · slides 38–46

**Vote and reveal · 8 minutes.** Ask which method puts a useful answer at rank 1. Order IDs and error codes are illustrative. They belong in the orders table or support index, respectively. The last three examples are prepared tour queries **7, 9 and 10**.

- **Waterproof bag:** both methods rank the bag described as “Not waterproof” first. Semantic finds the labelled waterproof tote at #2.
- **Gift under $10:** both put the $10 card first. Strictly under $10 excludes it. Add a price filter before ranking eligible products.
- **Damaged item return:** keyword returns nothing and semantic returns a jute bag. Route to the support policy. Allow the system to abstain when it has no relevant source.

**Fusion and evaluation · 17 minutes.** On **42**, have students compute **1/61 + 1/63 ≈ 0.0323** for a result ranked first in one list and third in the other. RRF uses ranks. Other fusion methods can combine normalized scores.

On **43–44**, run **demo.py eval** or use the slides. Recall@5 averages the share of labelled relevant products retrieved in the first five. The demo’s MRR averages the reciprocal rank of the first relevant item within five, with zero for misses.

| Method | Recall@5 | MRR |
| --- | ---: | ---: |
| Keyword (BM25) | 0.56 | 0.57 |
| Semantic | 0.95 | 0.88 |
| Equal-weight fusion | 0.90 | 0.85 |
| Weighted fusion (half weight for BM25) | 0.93 | 0.88 |
| SKU routing | 0.95 | 0.93 |

Point to the trade-off. Equal-weight fusion moved two SKUs from #2 to #1, while the opening query’s tumbler fell from #2 to #6 after tying the jute bag at the cutoff. SKU routing tied semantic recall and raised MRR on this set. The same 20 queries informed the choices. Ask students to name a separate set they would use for confirmation.

**Apply the decision guide · 8 minutes.** Use exact lookup for IDs, keyword search for known names or rare terms, and semantic search for descriptive intent. Compare routing and fusion for mixed traffic. Apply hard requirements with structured data. If a relevant result appears too low, test a reranker on the shortlist. Compare methods on the same labelled queries.

### 2:49–3:00 · Exit ticket and homework · slides 47–48

- **2 min.** Embeddings can support clustering and duplicate detection. The Vec2Text study recovered **92% of 32-token inputs exactly** in one reported setting. Treat embeddings of customer text as sensitive.
- **5 min.** Give two minutes to write, then debrief **“vegan snacks under £5 without nuts.”** Semantic retrieval can rank snack intent. Enforce strict price below £5 and use verified vegan and allergen fields when those are requirements. Exclude or explicitly flag records with missing allergen information. A reranker cannot verify whether an item is safe.
- **4 min.** Assign both items below and remind students that Class 5 starts with peer review.

**Before Class 5**

1. **Break the tea shop.** Find a keyword win, a semantic win, and a case where both fail. Explain each. Assign relevant SKUs wherever a relevant product exists, then compare the methods on the same fixed labelled set and report per-query outcomes plus recall@5. Handle any query with no eligible product separately. Record whether each method returned an irrelevant result, abstained or routed to the correct source. The demo evaluator requires at least one labelled SKU per query.
2. **Spec and failing tests.** Finish the Module 01 spec and construct failing tests for the risky decisions. Bring them to the Class 5 peer review. Use the [student handout](STUDENT.md) checklist.

## Appendix and references

| Slides | Use when asked about |
| --- | --- |
| [50–51][backup] | Additional plain-BM25 failures and keyword search features |
| [52–54][backup-vectors] | Vector operations, storage and exact NumPy scoring |
| [55][word2vec] | Word analogies and training-data bias |
| [56][hyde] | HyDE and hypothetical-answer retrieval |

- [Furnas et al. · The vocabulary problem in human-system communication](https://doi.org/10.1145/32206.32212)
- [EmbeddingGemma model card](https://huggingface.co/google/embeddinggemma-300m)
- [pgvector · Indexing, filters and distances](https://github.com/pgvector/pgvector)
- [Cormack et al. · Reciprocal rank fusion](https://doi.org/10.1145/1571941.1572114)
- [Morris et al. · Text embeddings reveal (almost) as much as text](https://aclanthology.org/2023.emnlp-main.765/)

[deck]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit
[opening]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p1
[keyword]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p5
[vectors]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.v_div
[coordinates]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p9
[training]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p20
[break]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p27
[demo]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p28
[scale]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p29
[failures]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p34
[close]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p41
[backup]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.class04_bm_cases
[backup-vectors]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.v_ops
[word2vec]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.p13
[hyde]: https://docs.google.com/presentation/d/14g6j8wruk_Glj7JKMhc3FMpKK_SfhXlVKyCa8eBBup4/edit#slide=id.class04_hyde
