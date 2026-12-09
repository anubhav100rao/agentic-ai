# Class 4 · Meaning as geometry: embeddings and semantic search (run sheet, 3 hours)

**Goal:** students can explain, without hand-waving, how a computer finds "something to keep my
coffee hot" when no product contains those words; and why the same machinery ranks a bag that is
*not* waterproof first for "waterproof bag".

**Format:** a theory class. Slides, whiteboard and one terminal demo (`demo/`), no student
laptops. Four short unplugged activities. The idea is hard, so we teach it once here in full, and
come back to it twice: from the inside of the model in C7, and as a production pipeline in C14–C15.

**Through-line:** *keyword search matches words; semantic search matches meaning; production
systems need both, and a way to measure which one is winning.*

**Running example:** the course's tea shop. Forty products in `demo/catalog.json`, real numbers
from a real embedding model (`google/embeddinggemma-300m`). Every number in this run sheet comes
from `demo/` unless it says otherwise, so you can show it live.

## Before class

- [ ] Run the demo once from the course `.venv`: `cd session-04-embeddings/demo && python demo.py
      tour`. It runs offline from the cache. If you want to type audience queries live, follow
      the install step in [demo/README.md](demo/README.md) the day before (1.2 GB model download).
- [ ] Open the deck (50 slides, Google Slides; the slide list is at the end). It already holds
      the `pairs`, `eval` and `map.svg` results, so the class still works if the terminal misbehaves.
- [ ] Run `python demo.py vectors` once: it prints every real number used in section 2.
- [ ] Have a whiteboard free for section 2: you'll draw a 2D vector and work one or two
      operations by hand.
- [ ] Print the **Human embedding** cards (12 products, section 3) and draw two axes on the
      whiteboard, or tape them on the floor.
- [ ] Print the **Find your pair** cards (section 4): 10 questions and 10 matching answers.
- [ ] The **Human HNSW** graph (section 5) is on slide 38.
- [ ] Facts marked **(re-check)** are from papers and blog posts up to 2025; check them once.

## Timeline

| Time | Min | Block | Slides |
|---|---|---|---|
| 0:00 | 8 | Hook: the search box challenge | 1–4 |
| 0:08 | 20 | 1 · Keyword search: how it works, and where it breaks | 5–10 |
| 0:28 | 20 | 2 · Vectors, from scratch: numbers, operations, storage, search | 11–18 |
| 0:48 | 30 | 3 · Meaning as coordinates (incl. *Human embedding*, 10 min) | 19–27 |
| 1:18 | 22 | 4 · How embedding models are made (incl. *Find your pair*, 6 min, no slide) | 28–32 |
| 1:40 | 10 | Break | 33 |
| 1:50 | 15 | Live demo: the tea shop, three ways | 34 |
| 2:05 | 20 | 5 · Searching millions of vectors fast (incl. *Human HNSW*, 8 min) | 35–39 |
| 2:25 | 28 | 6 · When semantic search fails, where BM25 wins, and hybrid (incl. *Keyword or meaning?*) | 40–48 |
| 2:53 | 7 | Beyond search · exit ticket · homework | 49–50 |

**If you are short on time:** cut *Find your pair* (describe it in one minute), skip slide 17
(storage) in section 2 since section 5 covers the sizes again, and shorten section 5 to HNSW only
(skip IVF and quantization). Never cut the live demo or the failures
section: they are the parts students remember and the parts C14 builds on. Never cut slides 46–47
either: without them the class can sound as if BM25 is obsolete, which it isn't.

---

## Hook · The search box challenge (0:00, 8 min) · slides 1–4

**Slide 3.** Show six products from the catalogue on screen, with descriptions:

- Instant coffee granules: "Freeze-dried granules. Just add hot water."
- Insulated travel tumbler: "Vacuum-sealed stainless steel with a leak-proof lid. Drinks stay
  steaming for six hours and chilled for twelve. Fits car cup holders."
- Vacuum flask 1L: "Steel thermos for long walks and picnics. Still steaming at the end of a day out."
- Hand coffee grinder, Cold brew coffee bags, Dark chocolate thins

A customer types: **"something to keep my coffee hot on the way to work"**.

Ask: *"Which product should come first?"* (Everyone says the tumbler.) Then: *"Which product shares
the most words with the query?"* Let them count. The tumbler shares **zero** meaningful words:
no "keep", no "coffee", no "hot", no "work". The instant coffee granules share "coffee" and "hot".

**Slide 4.** Reveal the real keyword search result (BM25, the ranking algorithm behind most search
boxes, then and now): #1 is **Instant coffee granules**. The tumbler isn't in the top five.

Say: *"You understood the customer instantly. The computer matched letters. Today is about how we
teach a computer to match meaning, and where that goes wrong."*

---

## 1 · Keyword search: how it works, and where it breaks (0:08, 20 min) · slides 5–10

**Slide 6: The inverted index.** The index at the back of a book: for every word, the pages it
appears on. Search engines do the same: `coffee → [COF-030, COF-034, FOD-063, …]`. A query looks
up each word and merges the lists. Fast, exact, and explainable: you can always say *why* a result
matched.

**Slide 7: Ranking with BM25, in three intuitions** (no formula needed on the slide):

1. **A word that appears more often in a document counts more**, but with diminishing returns:
   saying "tea" ten times doesn't make it ten times more relevant.
2. **Rare words count more than common ones.** "Matcha" appears in two products, so it is very
   informative; "tea" appears in a dozen, so it barely separates them. (This is IDF, inverse
   document frequency.)
3. **Long documents get a small penalty**, otherwise they would match everything.

Say: BM25 (1994) is still a strong baseline. When a paper claims a new search method, the first
question is "did it beat BM25?" **Common words like "the", "to" and "my" are thrown away first**
(stopwords); otherwise "a way to boil water" matches every product with "to" in it.

**Slide 8: The vocabulary problem.** Keyword search fails whenever the customer and the catalogue
use different words for the same thing:

| Customer says | Catalogue says |
|---|---|
| keep my coffee hot | vacuum-sealed, drinks stay steaming |
| a way to boil water | electric kettle, 40 to 100°C |
| help me sleep | calming evening infusion, good before bed |
| darjeling (typo) | Darjeeling |
| अदरक वाली चाय (Hindi: tea with ginger) | ginger root and lemon peel |

**Example to tell:** Furnas and colleagues (1987) asked people to name everyday objects and
commands, and found that two people chose the same word less than 20% of the time
**(re-check)**. Every search box has this problem. The next two slides show it, and five other limits,
on our own shop, then the hand-made patches people built.

**Ask the room:** "How would you fix 'help me sleep' with keyword search?" (A synonym list: sleep →
bedtime, calming, evening… Who maintains that list for 10,000 products in 12 languages?)

**Slide 9: BM25 matches words, not meaning: six ways that shows on our shop.** Every example is
real output of the demo's keyword search. The root cause in one sentence: BM25 sees a query and a
product as a *bag of words*. It counts the words they share, how rare they are and how long the
product is. Nothing else. For each card, read the query, ask what a shop assistant would bring,
then reveal:

| # | Limit | Query | What BM25 returns |
|---|---|---|---|
| 1 | Other words, same need (synonyms) | keep my drink cold | Cold brew bags, a jute bag, a cup that keeps drinks *warm*. The tumbler says "chilled": missed. |
| 2 | Same word, different need | a bag for my laptop | A teapot pin "for your jacket or bag", the jute bag, cold brew coffee bags |
| 3 | Negation is invisible | tea without caffeine | Assam ("plenty of caffeine") #2, matcha ("high in caffeine") #3; rooibos ("caffeine-free") not in the top 5 |
| 4 | Word order is thrown away | tea for a coffee lover / coffee for a tea lover | The same five products with identical scores |
| 5 | Spelling must match | tea pot · darjeling | "tea pot": the moka pot first, the glass teapot not in the top 5. "darjeling": nothing |
| 6 | Numbers are just words | gift under 10 dollars | The gift card ("from 10 to 100"), then cold brew bags ("pack of 10") |

The amber strip is the seventh failure: when no word overlaps there is nothing to rank. "a cheap
present", "something to help me sleep" and the Hindi query return zero results. **Ask:** "Are zero
results better or worse than wrong results?" Hold the answer: in section 6 semantic search has the
opposite problem, it always answers.

Say: this applies to the whole family (TF-IDF, BM25, BM25F with per-field weights, the other
scorers in Lucene and Elasticsearch). They differ in how they weight *shared* words. None of them
can score a word that isn't shared.

**Slide 10: Each failure got a hand-made patch, and every patch has a catch.** Read the problem and
the patch for each row, and let the room guess the catch before you reveal it:

| Problem | Classic patch | The catch |
|---|---|---|
| Different words | Synonym lists, query expansion | Someone writes and maintains them, per language and per shop; expansion adds noise |
| Word forms | Stemming: brewing → brew | Over-reaches: the Porter stemmer turns "universe" and "university" into "univers" |
| Typos | Spelling correction, fuzzy match | Also "fixes" brand names and codes: BRW-054 and BRW-053 are one edit apart |
| Word order | Phrase search: "tea lover" | Customers don't type quotation marks |
| Negation | Boolean NOT: tea -caffeine | Nobody types it, and it removes rooibos too, because "caffeine-free" contains "caffeine" |
| Other languages | One text analyser per language | Another pipeline for each language; a Hindi query still can't find English products |
| What people want | Learning to rank from clicks | Needs lots of traffic, and can only reorder what BM25 already found |

Search engines still ship all of these patches today; they're worth knowing, not history.

The dark card is the balance: **BM25 is not obsolete, and nobody should leave this section
thinking it is.** On the 40 SKU lookups keyword gets 40 right and semantic 38. It's explainable
(you can show which word matched), needs no model or GPU, and a new product is searchable the
moment it's indexed. Section 6 ends with a hybrid that uses both and beats either one alone.

**Bridge:** every patch is a hand-made attempt to teach the system that different words can mean
the same thing. Embeddings learn that from data. They fix some of these limits and bring new ones
of their own (section 6), so in practice you use both. First, the tool they're built on: the
vector.

---

## 2 · Vectors, from scratch (0:28, 20 min) · slides 11–18

Before meaning, the tool it's built on. Everything here is school maths, made concrete with the
tea shop. Live companion: `python demo.py vectors` prints every real number in this section.

**Slide 12: A vector is a list of numbers.** `[3, 2]` means 3 along the first axis, 2 along the
second. Draw it two ways on the board: as a **point** at (3, 2), and as an **arrow** from zero to
that point. The point answers "where is it?"; the arrow answers "which way does it point, and how
long is it?". Two numbers: a point on a page. Three: a point in this room. 768: a point nobody can
picture, but every rule below works the same in 768 dimensions as in 2. *Reason in 2D, compute in
768D.* Ask: "What's the vector for where you're sitting?"

**Slide 13: What one number means.** If we design the axes ourselves, every number has a name:

| | hot drinks | food | carrying |
|---|---|---|---|
| travel tumbler | 0.7 | 0.0 | 0.9 |
| wildflower honey | 0.2 | 0.9 | 0.1 |

A real model learns its own axes. The tumbler, as EmbeddingGemma sees it:
`[-0.048, -0.006, 0.089, 0.090, 0.009, 0.004, … 762 more]`. All 768 numbers sit between −0.11 and
0.12, 316 of them are close to 0, and number 3 is not "about coffee". Say: *"One number on its own
tells you nothing. Meaning lives in how vectors compare with each other."*

**Slide 14: Six operations do almost all the work.** With a = [3, 2] and b = [1, 4]; work one or
two on the board.

| Operation | Example | Why we care |
|---|---|---|
| Add, subtract | a + b = [4, 6]; a − b = [2, −2] | A difference is a direction: "king − man + woman" (section 3) |
| Scale | 2 × a = [6, 4] | Same direction, longer arrow |
| Length (norm) | \|a\| = √(3² + 2²) = 3.61 | How long the arrow is |
| Dot product | a · b = 3×1 + 2×4 = 11 | Large when arrows point the same way, 0 at right angles, negative when opposite. The one search uses |
| Normalise | a ÷ \|a\| = [0.83, 0.55] | Length becomes 1; only the direction is left |
| Average | (a + b) ÷ 2 = [2, 3] | A sentence from its words (section 3), a customer from their purchases. In the demo, the average of the tumbler and the flask recommends the double-walled glass cup |

**Slide 15: A worked example with three dimensions.** The axes are human-readable:
*about hot drinks*, *about food*, *about carrying around*.

| | hot drinks | food | carrying |
|---|---|---|---|
| query: "keep my coffee hot on the go" | 0.9 | 0.1 | 0.8 |
| travel tumbler | 0.7 | 0.0 | 0.9 |
| wildflower honey | 0.2 | 0.9 | 0.1 |

- **Dot product:** query·tumbler = 0.63 + 0 + 0.72 = **1.35**; query·honey = 0.18 + 0.09 + 0.08 =
  **0.35**.
- **Cosine similarity:** the dot product divided by both lengths, so only the *direction* counts.
  Query–tumbler **0.98**, query–honey **0.31**.
- **Distance:** straight-line distance between the points. Tumbler 0.25 away, honey 1.27 away.

**Slide 16: Our model's vectors have length 1, so all three agree.** Real numbers from the demo:

| Pair | Dot product | Cosine | Distance |
|---|---|---|---|
| tumbler vs vacuum flask | 0.596 | 0.596 | 0.899 |
| tumbler vs wildflower honey | 0.283 | 0.283 | 1.197 |

When both lengths are 1, cosine *is* the dot product, and distance² = 2 − 2 × cosine (check on the
board: 0.899² = 0.808 = 2 − 2 × 0.596). So all three give the same ranking. Why it matters: a
vector database makes you pick an operator when you build the index. pgvector has `<#>` (negative
inner product), `<=>` (cosine distance) and `<->` (straight-line distance). With length-1 vectors,
use inner product, the cheapest. With vectors that aren't normalised the three disagree; cosine is
the usual safe choice.

**Slide 17: How a vector is stored.** Each number is a 32-bit float, 4 bytes. One vector: 768 × 4 =
**3,072 bytes, about 3 KB**. The catalogue is a table: metadata (SKU, price) next to the 768
numbers; without the metadata, a 40 × 768 matrix of **120 KB**. Scale it up: a million products is
3 GB, a hundred million about 300 GB, which is why section 5 shrinks the numbers (float16: 2 bytes,
int8: 1 byte, 1 bit: 32× smaller). Where it lives: a NumPy file (our demo), a vector column in
Postgres with pgvector (C14), or a vector database. Production rule: **store the model name with
the vector.** Vectors from two models can't be compared; changing models means re-embedding.

**Slide 18: Brute-force search is one matrix multiplication and a sort.**

1. Embed the query with the same model: 768 numbers.
2. Dot product with every product: stack them as a matrix and it's `scores = catalogue @ query`,
   40 scores.
3. Sort and keep the top k: `top5 = (-scores).argsort()[:5]`.

For the opening query: double-walled glass cup 0.445, **tumbler 0.427**, cold brew bags 0.427,
instant coffee 0.417, **flask 0.417** (bold: the two we labelled relevant). 30,720 multiplications,
about 3 µs. Point out how close the scores are; section 3 explains why. Then the problem: 100
million products is 77 billion multiplications per query. That's section 5.

Bridge: *"We know what vectors are and how to search them. Where do the numbers come from, and why
do similar meanings land close together?"*

---

## 3 · Meaning as coordinates (0:48, 30 min) · slides 19–27

**Slide 20: The big idea.** Give every piece of text a **position** in a space, so that texts with
similar meaning sit close together. Search becomes geometry: put the query in the same space and
take its nearest neighbours. That position is a vector, called an **embedding**.

**Activity: Human embedding (10 min) · slide 21.** Whiteboard (or floor tape) with two axes:

- left ↔ right: **tea ↔ coffee**
- bottom ↔ top: **something you eat or drink ↔ something you use**

Hand out 12 product cards: Assam tea, Sencha, Chamomile, Espresso beans, Decaf Colombia, Cold brew
bags, Tea infuser ball, Moka pot, Hand grinder, Matcha whisk, Travel tumbler, Jute shopping bag.
Students come up one at a time and place their card. Let the room argue about each.

Then three moves:

1. **Search.** Hold up a query card: "something to brew loose leaves". Where does it go? Which
   cards are nearest? (Infuser ball, maybe the matcha whisk.) That is semantic search.
2. **Collision.** Where do the tumbler and the jute bag go? Neither is really tea or coffee. They
   get squeezed into the middle, next to things they have nothing to do with. Two dimensions
   aren't enough.
3. **Add an axis.** Ask the room for a third: "hot ↔ cold"? "at home ↔ on the move"? Every new axis
   separates something. Real models use **hundreds**: the one in our demo uses 768.

Say: *"Nobody chose those 768 axes. The model learned them from billions of examples, and most of
them have no human name, as we saw on slide 13. But the principle is exactly what you did on the
board."*

**Slide 22: Where the positions come from.** The *distributional hypothesis*. The linguist J. R.
Firth (1957): "You shall know a word by the company it keeps." Words that appear in similar
contexts have similar meanings. "Rooibos" and "chamomile" both appear near "caffeine-free",
"bedtime", "infusion"; a model reading enough text puts them close together without ever being
told they are both herbal teas.

**Slide 23: The famous demo: word2vec (Google, 2013).** Train a small network to predict a word
from its neighbours on billions of words, and keep its internal vectors. Directions in the space
start to mean something (this is the add-and-subtract operation from slide 14):

```
vector("king") − vector("man") + vector("woman")  ≈  vector("queen")
vector("Paris") − vector("France") + vector("Japan")  ≈  vector("Tokyo")
```

Two honest caveats, which make good discussion:

- The analogy trick is less magic than it looks. In the standard test the input words are excluded
  from the answer; without that rule, the nearest vector to "king − man + woman" is usually
  "king" itself.
- **Embeddings learn our biases too.** Bolukbasi and colleagues (2016) found analogies in word2vec
  such as "man is to computer programmer as woman is to homemaker". The model learned the
  statistics of its training text, including the unfair parts. This is the first of many times in
  the course that "the model reflects its data" will matter.

**Slide 24: Show the real map.** `map.svg` from the demo: all 40 products, their 768 numbers squashed
to 2 for display. Point out what nobody programmed: teas cluster together; coffee sits next to
biscuits and chocolate; equipment forms its own island; the jute bag, waxed tote and picnic
blanket sit together (things that deal with rain).

Warn: *squashing 768 dimensions into 2 throws most information away* (this is PCA, a standard way
to find the two directions with the most spread). Two products far apart on this picture may be
close in the real space. Never draw conclusions from a 2D plot alone.

**Slide 25: Words vs sentences.** word2vec gives one vector per *word*. For search we need one per
*query* and per *product*. The naive way: average the word vectors (operation 6 from slide 14).
Problem: "dog bites man" and "man bites dog" contain the same words, so their average is
**identical**. Section 4 shows how modern models do better; the next slide shows how much better.

**Slide 26: Real scores look strange: `python demo.py pairs`.** Show the output and let the room
react to each line:

| Sentence A | Sentence B | Cosine |
|---|---|---|
| The cat sat on the mat. | A kitten was resting on the rug. | 0.83 |
| How do I cancel my order? | I want to stop my purchase. | 0.72 |
| Dog bites man. | Man bites dog. | **0.96** |
| I want to cancel my order. | I don't want to cancel my order. | **0.80** |
| This bag is waterproof. | This bag is not waterproof. | **0.89** |
| How do I cancel my subscription? | How do I start a subscription? | 0.76 |
| I sat on the river bank. | I opened a bank account. | 0.59 |
| Where is my parcel? | मेरा पार्सल कहाँ है? (Hindi, same question) | 0.76 |
| Quarterly tax filing deadline. | Recipe for banana bread. | **0.29** |

Questions to ask, one at a time:

- "The cat and the kitten share *no words* and score 0.83. Why?" (Meaning, not words.)
- "Man bites dog scores 0.96 with dog bites man. Is that good?" (Word order is mostly lost.
  Fine for finding a topic, bad for who-did-what.)
- "Cancel vs don't cancel: 0.80. Would you route a support ticket on this?" (No. Hold that
  thought for section 6.)
- "The tax deadline and banana bread have nothing in common, yet score 0.29, not 0. Why?"

**Slide 27: Why scores never reach 0.** Two random directions in 768-dimensional space are almost
exactly perpendicular: their cosine is 0.00 ± 0.04 (try it: `numpy`, a few lines). But real
embeddings don't spread across the whole space; they crowd into a narrow cone. In our catalogue,
the *least* similar pair of products still scores 0.22, and the average pair 0.41. That's why the
top five on slide 18 were bunched between 0.445 and 0.417.

Takeaway for engineers: **similarity scores are relative, not absolute.** 0.5 can be a great match
in one model and a poor one in another; even the same model gives different scales for different
tasks. Rank by score; never hard-code "0.7 means relevant" without measuring it on your own data.

---

## 4 · How embedding models are made (1:18, 22 min) · slides 28–32

**Slide 29: The evolution of embedding models** (an image: one-hot → word2vec → BERT). Walk it
left to right:

- **One-hot encoding** (the early approach): every word gets its own axis, a 1 in its own column
  and 0 everywhere else. Every pair of words is equally far apart, so "cat" is no closer to "dog"
  than to "tree". No meaning at all, only identity.
- **word2vec (2013):** what we just saw in section 3. Words that keep the same company end up
  close, and arithmetic like king − man + woman ≈ queen starts to work.
- **BERT (2018):** a transformer (the architecture you'll build in C8). Modern embedding models
  descend from it. Two improvements over word2vec:

1. **Context changes the vector.** "Bank" in "river bank" and "bank account" get different
   vectors, because each word looks at its neighbours first. (Our pair: 0.59, clearly related by
   the shared word, clearly not the same meaning.)
2. **One vector for the whole text.** The model reads the whole sentence and squeezes it into a
   single vector, usually by averaging the per-token vectors at the end ("pooling").

**Activity: Find your pair (6 min) · no slide; run it between slides 29 and 30.** Hand out 20
cards: 10 customer questions ("Will this keep tea hot all day?") and their 10 matching product
answers ("Vacuum flask: still steaming at the end of a day out"). Everyone finds their partner
without showing cards, only by describing them. Then ask: *how did you know who wasn't your pair?*

| Question card | Answer card |
|---|---|
| Will this keep tea hot all day? | Vacuum flask: still steaming at the end of a day out |
| Something to help me wind down at night? | Chamomile flowers: a calming evening infusion |
| I can't eat gluten. Any biscuits? | Almond biscuits: made without wheat or gluten |
| What do I need to make matcha properly? | Bamboo whisk: 100 prongs for a smooth, frothy bowl |
| I want espresso, but I only have a gas stove. | Moka pot: classic aluminium stovetop espresso maker |
| Coffee that won't keep me awake? | Decaf Colombia: 99.9% caffeine-free |
| How do I keep loose tea fresh? | Airtight caddy: keeps leaves away from light and moisture |
| Coffee ready by morning, no machine? | Cold brew bags: steep overnight in the fridge |
| A present I can send by email? | Gift card: delivered by email, never expires |
| A bag for shopping in the rain? | Waxed canvas tote: keeps the rain out |

Some cards are deliberately close: decaf and chamomile both suit "won't keep me awake", and the
flask and the tote both suit a day outdoors. If people pair them wrongly, that is the
hard-negative point on the next slide.

**Slide 30: Contrastive training: what you just did.** An embedding model is trained on millions of
matching pairs: question and answer, title and article, search query and the page people clicked.
For each batch:

- **pull** each matching pair closer together;
- **push** it away from every other item in the batch (the "in-batch negatives": everyone in the
  room who *wasn't* your pair).

Key papers: Sentence-BERT (2019) made this practical for sentences; Dense Passage Retrieval (Meta,
2020) used it for search. The model only learns the distinctions its training data forces it to
make. If training rarely contains pairs like "cancel / don't cancel" as *negatives* (examples it
must push apart), the model never learns that "don't" matters. These deliberately confusing
negatives are called **hard negatives**, and good ones are a big part of what separates a strong
embedding model from a weak one.

**Slide 31: How embedding models work** (an image). Walk the three panels:

1. **The pipeline:** text goes into an encoder (a transformer) and comes out as one dense vector.
   Ours has 768 numbers; the image's 1,536 is OpenAI's size. No single number has a human meaning
   (slide 13).
2. **The space:** similar meanings land close together ("kitten" next to "cat", "bank" next to
   "finance"). Short distance means high similarity: the cosine from section 2.
3. **The uses:** similarity, search and RAG, clustering and classification. Everything after the
   break builds on this picture.

The deck no longer has its own slides for the next two points. Say them over this image if there's
time; both come back later (the reranker in section 6, the query prefix in the demo).

**Same space, different things.** Contrastive training works for any two things that can be
paired:

- **Across languages.** Train on translated pairs, and "Where is my parcel?" lands next to its
  Hindi translation (0.76 in our demo). A Hindi query finds English products with no translation
  step: `tour` query 4.
- **Across images and text.** OpenAI's CLIP (2021) was trained on 400 million image–caption pairs.
  A photo of a teapot and the words "a teapot" land in the same place. This is how "search your
  photos for 'beach at sunset'" works.
- **Queries vs documents.** A query ("help me sleep") and the document that answers it ("calming
  evening infusion") don't *mean* the same thing; one answers the other. Many models therefore
  embed them differently: our demo's model adds `task: search result | query:` before queries
  and `title: none | text:` before products. Use the wrong prefix and quality drops quietly.

**Bi-encoder vs cross-encoder.** Two ways to score a query against a document:

| | Bi-encoder (embedding model) | Cross-encoder (reranker) |
|---|---|---|
| How | Embeds query and document separately, compares vectors | Reads query and document *together*, outputs a score |
| Speed | Documents embedded once, in advance; a search is one vector comparison per document | Must run the model on every (query, document) pair at query time |
| Accuracy | Good | Better: it can see "not" next to "waterproof" |
| Use | Find the top 100 from millions | Re-order those 100, keep the best 5 |

This two-stage pattern (retrieve, then rerank) is how most production search works. C14 builds it.

**Slide 32: Choosing an embedding model.** The questions to ask, in order:

1. **Languages and domain.** Does it cover your customers' languages? Medical, legal or code text?
2. **Input length.** How many tokens can it read? Longer text gets truncated or blurred.
3. **Dimensions = storage and speed.** 768 numbers × 4 bytes = 3 KB per item (slide 17).
   **Matryoshka** models (2022; OpenAI's text-embedding-3 and our demo's EmbeddingGemma) are
   trained so the *first* numbers carry the most meaning, so you can cut vectors short. In our
   demo, cutting from 768 to 128 numbers makes them six times smaller and drops recall@5 from 0.95
   to 0.88 (`python demo.py eval 128`). Like Russian dolls: smaller versions inside the big one.
4. **API or open weights.** An API is easy but sends your text to a provider and costs per token;
   an open model runs on your hardware (our demo runs on a laptop CPU).
5. **Benchmarks are a starting point.** The MTEB leaderboard on Hugging Face ranks models across
   many tasks **(re-check current leaders)**. Your data isn't on it: build 20 labelled queries
   like `demo/` and test two or three candidates.

**One rule to remember:** vectors from different models live in different spaces. You can't compare
a vector from model A with one from model B, so changing models means **re-embedding everything**.

---

## Break (1:40, 10 min) · slide 33

---

## Live demo: the tea shop, three ways (1:50, 15 min) · slide 34

Run `python demo.py tour` and press Enter between queries. Before each one, ask the room to
predict which column wins. Show queries 1–6 now; save 7–10 for section 6.

| # | Query | What happens | Point to make |
|---|---|---|---|
| 1 | something to keep my coffee hot on the way to work | Keyword: instant coffee first. Semantic: tumbler #2, flask #5 | The hook, answered. Notice the semantic scores: 0.44, 0.43, 0.43, 0.42, 0.42. Barely any gap. |
| 2 | a way to boil water | Keyword: products mentioning "water". Semantic: kettle #2 | No shared words, still found. Not #1: semantic search isn't magic. |
| 3 | darjeling | Keyword: nothing. Semantic: Darjeeling #1 | Typos come for free. |
| 4 | अदरक वाली चाय | Keyword: nothing. Semantic: lemon and ginger #1, masala chai #2 | Cross-language search, no translation step. |
| 5 | TEA-016 | Both find it, but keyword by a mile (4.44 vs 1.71), semantic narrowly (0.55 vs 0.47) | Exact identifiers are keyword territory. |
| 6 | BRW-054 | Keyword: the moka pot. Semantic: BRW-053, the pour-over dripper | Close in characters ≠ the same thing. Across all 40 SKUs, semantic gets 38 right; keyword gets 40. |

**If you have the model installed, take two queries from the room.** Good prompts to
suggest: "a present for someone who loves coffee", "something for a picnic", "a teapot for one
person". Before showing results, ask the room what *should* come first.

---

## 5 · Searching millions of vectors fast (2:05, 20 min) · slides 35–39

**Slide 36: Brute force, and why it stops working.** Exact search (slide 18) compares the query
with every vector. 40 products: 3 µs. Do the arithmetic on the board:

| Items | Dimensions | Memory (4 bytes each) |
|---|---|---|
| 1 million | 768 | 3 GB |
| 1 million | 1,536 | 6 GB |
| 100 million | 768 | 307 GB |

One million comparisons per query is fine on one machine at low traffic. A hundred million, at a
thousand queries a second, is not. So production systems use **approximate nearest neighbour
(ANN)** search: give up a little accuracy for a lot of speed. The accuracy you keep is measured as
**recall**: of the true 10 nearest, how many did the index find?

**Slide 37: Three ideas behind every vector index.** Use the shop as the metaphor:

1. **IVF (clusters), "visit only the right aisles".** Group all vectors into, say, 1,000 clusters
   in advance (k-means). At query time, find the few nearest cluster centres and search only
   inside those. Miss: the best item sits just over the border in an aisle you skipped.
2. **HNSW (a graph), "ask a well-connected friend".** Each vector is linked to a few close
   neighbours, plus a top layer of long-distance links (like motorways above local roads).
   Search starts on the motorway, jumps toward the query, drops down a layer, and walks greedily
   to ever-closer neighbours. Same idea as "six degrees of separation". The default in most
   vector databases and in pgvector.
3. **Quantization, "write smaller numbers".** Store each number in 8 bits instead of 32 (4×
   smaller), or even 1 bit: only "positive or negative" (32× smaller). Compare cheaply with the
   small vectors, then re-check the top results with the full ones.

**Activity: Human HNSW (8 min) · slide 38.** Put a graph on the slide: about 15 dots labelled with
products, each linked to 2–3 nearby dots, plus 3 long links. Mark a query point near "Chamomile".

- **Round 1, brute force.** The room measures the distance from the query to every dot: 15
  comparisons.
- **Round 2, greedy.** Start at a fixed entry dot. At each step, look only at the current dot's
  neighbours and move to whichever is closest to the query. Stop when no neighbour is closer.
  Count the comparisons (usually 5–7).
- **Round 3, the trap.** Start from a different entry dot, placed so the greedy walk gets stuck on
  a dot that is closer than its neighbours but isn't the true nearest (a "local minimum"). That is
  exactly why ANN recall is 95–99%, not 100%, and why HNSW keeps several candidates at each step
  instead of one.

**Slide 39: What a "vector database" actually is.** An ANN index plus the boring, essential parts:
adding and deleting items, storing metadata next to vectors, **filtering** ("in stock, under $20"),
backups and scaling. Options range from a library (FAISS, Meta 2017) to an extension of a
database you already run (**pgvector** for Postgres, which this course uses from C14) to dedicated
services (Qdrant, Weaviate, Milvus, Pinecone and others), and search engines that added vectors
(Elasticsearch, OpenSearch).

**The filtering trap, worth one minute:** "the 10 most similar products that are in stock and
under $20". Filter *after* the vector search, and the top 10 may contain zero cheap items. Filter
*before*, and the HNSW graph is full of holes. Good vector databases handle this specially; ask how
yours does before you depend on it.

Advice: start with what you already run (Postgres + pgvector). Move to a dedicated system when you
can name the problem it solves for you.

---

## 6 · When semantic search fails, where BM25 wins, and hybrid (2:25, 28 min) · slides 40–48

**Quick-fire: Keyword or meaning? (4 min) · slides 41–42.** Read each query; the room votes keyword,
semantic or neither. Then reveal (from `demo/` where marked).

| Query | Winner | Why |
|---|---|---|
| ORD-10442 (an order number) | Keyword | Exact identifier |
| something cosy for a rainy evening | Semantic | No product says "cosy" or "rainy evening" |
| "Error E-1042 on checkout" | Keyword | Codes and jargon the model has never seen |
| waterproof bag (`tour` 7) | **Neither** | Both put the "Not waterproof" jute bag first |
| gift under 10 dollars (`tour` 9) | **Neither** | The $10 card is not under $10; the $45 box ranks second |
| how do I return a damaged item (`tour` 10) | **Neither** | Not a product question at all |

**Slide 43: The failure gallery.** Run `tour` 7–10 live, then name each failure:

1. **Negation.** "Waterproof" and "not waterproof" score 0.89. The vector captures the *topic*
   (bags, rain) and barely registers the "not". Same for "tea without caffeine": semantic does put
   rooibos and lemon-ginger first, but ceremonial matcha ("High in caffeine") is third.
2. **Numbers and constraints.** Vectors don't do arithmetic. "Under 10 dollars" becomes "something
   about money and gifts". Prices, dates, sizes and stock belong in **metadata filters**, not in
   the embedding.
3. **Exact identifiers and rare words.** SKUs, order numbers, error codes, people's names, new
   product names. The model sees characters, not identities: BRW-054 → BRW-053.
4. **It always answers.** Semantic search returns the five *nearest* items even when nothing is
   relevant: "how do I return a damaged item" returns a jute bag (score 0.16). Keyword search
   returns nothing, which is more honest. In C15 this becomes the "I don't know" path.
5. **Similar is not the same as relevant.** "How do I cancel my subscription?" and "How do I start a
   subscription?" score 0.76. Same topic, opposite intent.
6. **Long text blurs.** One vector for a 20-page policy averages every topic in it, and matches
   none of them well. That's why documents are cut into chunks first (C14).

Connect to the course stories: the Cursor support bot invented a "one device per subscription"
policy. A retrieval system that returns *something about subscriptions* with high similarity, but
not the passage that answers the question, gives a model exactly the material it needs to sound
confident and be wrong.

**Slide 44: Fix 1, hybrid search with reciprocal rank fusion.** Run both searches, then merge the
two ranked lists. Scores from BM25 (0 to ~10) and cosine (0 to 1) can't be added directly, so
**reciprocal rank fusion** (Cormack and colleagues, 2009) ignores the scores and uses only
positions:

```
score(item) = Σ over each list:  1 / (60 + rank in that list)
```

Worked example: an item ranked 1st by keyword and 3rd by semantic scores 1/61 + 1/63 = 0.0323. An
item ranked 2nd by semantic only scores 1/62 = 0.0161. Agreement between the two methods wins.

**Slide 45: Then measure it: `python demo.py eval`.** Twenty queries, each labelled with the
products a shop assistant would call relevant. Plain hybrid first:

| | Keyword | Semantic | Hybrid (plain RRF) |
|---|---|---|---|
| recall@5 (share of relevant products in the top 5) | 0.56 | **0.95** | 0.90 |
| MRR (1 ÷ rank of the first relevant product, averaged) | 0.57 | **0.88** | 0.85 |

Plain hybrid fixed the two SKU misses (BRW-054 and FOD-060 move from rank 2 to rank 1) but pushed
four queries down: the opening query, "a way to boil water" and "waterproof bag", plus "tea
without caffeine" from 1st to 2nd. The opening query is the closest call: the tumbler ties
exactly with the jute bag for 5th (16.129 each) and loses the tie, so it lands 6th. This happens
because plain RRF gives BM25 equal say even where it has nothing useful to add. **Don't let the
room conclude "hybrid doesn't work".** This is about *plain* fusion on a query set that is mostly
descriptive. The next slide tunes it.

**Slide 46: Give BM25 the lead on IDs, and hybrid beats both.** The same `eval` prints two more
columns:

| | recall@5 | MRR | How it combines them |
|---|---|---|---|
| Keyword (BM25) | 0.56 | 0.57 | words only |
| Semantic | 0.95 | 0.88 | meaning only |
| Hybrid, plain fusion | 0.90 | 0.85 | both lists, equal say |
| Hybrid, BM25 at half weight (`weighted`) | 0.93 | 0.88 | both lists, BM25 counts half |
| **Hybrid, IDs routed to BM25** (`routed`) | **0.95** | **0.93** | a SKU-shaped query goes to BM25, the rest to semantic |

Routing is hybrid search by rule rather than by fusion, and it's how many shops already treat order
numbers and product codes. Two things to say out loud:

- **BM25 alone put a right answer first on 11 of the 20 queries:** the SKUs and short exact ones
  like "matcha", "decaf" and "moka pot". It isn't bad at search; it's bad at the particular queries
  where the words don't match.
- **Honest caveat:** we chose the 0.5 weight and the SKU rule after looking at these same 20
  queries, so the numbers flatter the hybrids. Tune on one labelled set, confirm on another. C14
  and C17 build that habit.

In production the common recipe is BM25 and vectors in parallel, fuse, then a reranker over the
top 50 to 100 (C14).

**Slide 47: Keyword, semantic or hybrid: each one wins somewhere.** The class in one slide.

| BM25 wins | Semantic wins | Hybrid wins |
|---|---|---|
| Exact IDs: SKUs, order numbers, error codes | Different words for the same need | Real traffic mixes both kinds of query |
| New names the model never saw in training | Typos and other languages | Run both, fuse, rerank the top |
| Short exact queries: "matcha", "moka pot" | Descriptive needs: "something cosy for a rainy evening" | Our shop: 0.95 / 0.93 with IDs routed to BM25 |
| Unfamiliar domains: in BEIR (Thakur et al., 2021), BM25 beat most neural retrievers of the time on datasets they weren't trained on **(re-check)** | Questions phrased nothing like the catalogue | Built into Elasticsearch, OpenSearch, Weaviate, Vespa and Qdrant; in Postgres, full-text search next to pgvector (C14) |
| Explaining why a result matched; no model to host; new items searchable at once | | |

**Ask the room:** "For ShopDesk's support assistant, which queries would you send to BM25?"
(Order numbers, error codes, product names.)

The line to remember: **BM25 isn't obsolete.** It's the baseline every new method must beat, and
one half of most production search. The real question is not keyword or semantic, but which mix,
measured on your own queries.

**Slide 48: The other fixes, in the order you'd try them:**

- **Metadata filters** for anything structured: price, stock, category, date, language.
- **Weighted fusion**: give the keyword list less say, or switch it on only when the query looks
  like an ID.
- **A reranker** (a cross-encoder, section 4): reads query and product together, so it can see the
  "not" in "not waterproof".
- **Query rewriting**: let a language model turn "something for a rainy evening, nothing over a
  tenner" into `{query: "cosy evening drink", max_price: 10}`.
- **HyDE** (2022): have a language model write a *fake* ideal answer, embed that instead of the
  question. Answers look more like documents than questions do.
- **A relevance threshold**, set from labelled data, so "return a damaged item" gets "no
  products found" and goes to the help centre instead.

---

## Beyond search, exit ticket and homework (2:53, 7 min) · slides 49–50

**Slide 49: Embeddings are everywhere, not just in search.** One line each:

- **Recommendations:** "customers who viewed this also liked": the nearest products to this one.
- **Duplicates:** two support tickets about the same bug, two listings for the same product.
- **Clustering:** embed 10,000 support tickets, group them, read one per group: instant themes.
- **Classification with few examples:** embed 20 labelled tickets per category; label new ones by
  their nearest neighbours.
- **Semantic caching:** reuse an LLM answer for a "similar enough" question. Careful: "cancel my
  order" and "don't cancel my order" scored 0.80.
- **Privacy warning:** embeddings are not anonymised data. Vec2Text (2023) reconstructed most short
  input texts exactly from their embeddings **(re-check figure: 92% of 32-token texts)**. A vector
  store of customer messages is customer data: a deletion request must reach it too (C21).

**Exit ticket (slide 50), one paragraph:** *"A customer searches your shop for 'vegan snacks under
£5 without nuts'. Which parts of that query should semantic search handle, which need filters, and
which might fail? Why?"* (Expected: "vegan snacks" → semantic; "under £5" → price filter;
"without nuts" → negation risk: needs an allergen filter or a reranker.)

**Homework (due before Class 5, Saturday):**

1. **Break the tea shop** (about 1 hour). Install the demo (see [demo/README.md](demo/README.md)) and
   find: one query where keyword clearly beats semantic, one where semantic clearly wins, and
   one where both fail. For each, explain *why* using today's ideas. Then add your three queries,
   with labels, to `GOLDEN` in `demo.py` and report how recall@5 changes for each method.
2. **Spec and failing tests for your Module 01 deliverable** (the spec-first work moved here from
   the old Class 4 plan; see [STUDENT.md](STUDENT.md) for the checklist). Class 5 opens with a peer
   review of these.

---

## Slide list

The deck is in Google Slides; speaker notes on every slide repeat the talk track above. *Find your
pair* has no slide: run it between slides 29 and 30.

| # | Slide | # | Slide |
|---|---|---|---|
| 1 | Title | 26 | Real scores: `pairs` |
| 2 | Agenda | 27 | Scores are relative: never near 0 |
| 3 | The search box challenge | 28 | **4 · How embedding models are made** |
| 4 | What keyword search returned | 29 | The evolution of embedding models (image) |
| 5 | **1 · Keyword search** | 30 | Contrastive training; hard negatives |
| 6 | The inverted index | 31 | How embedding models work (image) |
| 7 | BM25 in three ideas | 32 | Choosing a model |
| 8 | The vocabulary problem | 33 | Break |
| 9 | BM25's six limits on our shop | 34 | Live demo: `tour` 1–6 |
| 10 | Patches and their catches | 35 | **5 · Searching millions of vectors** |
| 11 | **2 · Vectors, from scratch** | 36 | Brute force stops working at scale |
| 12 | A vector: point or arrow | 37 | IVF · HNSW · quantization |
| 13 | What one number means | 38 | Activity: human HNSW |
| 14 | Six operations | 39 | What a vector database is |
| 15 | Worked example: dot, cosine, distance | 40 | **6 · Failures, fixes, hybrid** |
| 16 | Length 1: the three measures agree; pgvector operators | 41 | Vote: keyword or meaning? |
| 17 | Storage: 3 KB a vector, a matrix of them | 42 | The reveal |
| 18 | Brute-force search: multiply and sort | 43 | Six failures |
| 19 | **3 · Meaning as coordinates** | 44 | Hybrid search and RRF |
| 20 | Text as a position | 45 | Measure it: plain hybrid slips |
| 21 | Activity: human embedding | 46 | Tuned hybrid beats both |
| 22 | The company a word keeps | 47 | Each one wins somewhere |
| 23 | word2vec and its caveats | 48 | Fixes, in order |
| 24 | The real map | 49 | Beyond search |
| 25 | Averaging words loses order | 50 | Exit ticket and homework |

## Likely questions

- **"Is BM25 obsolete now that we have embeddings?"** No. It's still the best tool for exact
  identifiers, rare words and new names, it's explainable and cheap, and it's one half of most
  production search systems. On our own eval it put a right answer first on 11 of 20 queries, and
  the best result came from a hybrid that sends IDs to BM25 (slides 46–47).
- **"Is this how ChatGPT understands text?"** Related, not the same. A chat model has an embedding
  layer for each *token* inside it (C7), and builds meaning layer by layer (C8). An embedding model
  is trained specifically to output *one* vector per text for comparison. Same idea, different job.
- **"Why not just ask an LLM to pick the best product?"** For 40 products you could. For 4 million,
  you can't fit them in the context, and it would cost a fortune per search. Embeddings narrow
  millions to a hundred; a model (or reranker) can then choose among those.
- **"Do embeddings understand meaning?"** They capture which texts appear in similar contexts.
  That works remarkably well for topic and paraphrase, and badly for negation, numbers and logic,
  as you saw. "Understand" is the wrong word; "position by use" is closer.
- **"Which vector database should we use?"** The one that fits what you already run, until you can
  name a problem it doesn't solve. For this course: Postgres + pgvector.
- **"How many dimensions do I need?"** Measure. Our 40 products lose a little at 128; a million
  documents may need more. Matryoshka models let you test without re-embedding.

## Sources

- Furnas et al., *The vocabulary problem in human-system communication* (1987).
- Robertson et al., *Okapi at TREC-3* (1994): BM25.
- Mikolov et al., *Efficient estimation of word representations in vector space* (2013): word2vec. https://arxiv.org/abs/1301.3781
- Bolukbasi et al., *Man is to computer programmer as woman is to homemaker?* (2016). https://arxiv.org/abs/1607.06520
- Reimers and Gurevych, *Sentence-BERT* (2019). https://arxiv.org/abs/1908.10084
- Ethayarajh, *How contextual are contextualized word representations?* (2019): the narrow cone.
- Karpukhin et al., *Dense passage retrieval for open-domain question answering* (2020). https://arxiv.org/abs/2004.04906
- Radford et al., *Learning transferable visual models from natural language supervision* (CLIP, 2021). https://arxiv.org/abs/2103.00020
- Kusupati et al., *Matryoshka representation learning* (2022). https://arxiv.org/abs/2205.13147
- Gao et al., *Precise zero-shot dense retrieval without relevance labels* (HyDE, 2022). https://arxiv.org/abs/2212.10496
- Morris et al., *Text embeddings reveal (almost) as much as text* (Vec2Text, 2023). https://arxiv.org/abs/2310.06816
- Malkov and Yashunin, *Efficient and robust approximate nearest neighbor search using HNSW graphs* (2016). https://arxiv.org/abs/1603.09320
- Cormack, Clarke and Büttcher, *Reciprocal rank fusion outperforms Condorcet and individual rank learning methods* (2009).
- Google, *EmbeddingGemma* model card (2025): the demo's model, including its query and document prefixes.
- MTEB leaderboard (Hugging Face).

Check each link once before sharing the list with students.
