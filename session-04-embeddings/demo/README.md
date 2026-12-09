# Class 4 demo: searching the tea shop

Keyword search (BM25), semantic search (embeddings + cosine) and hybrid search (reciprocal rank
fusion), side by side, on a 40-product tea shop catalogue (`catalog.json`).

The embedding model is `google/embeddinggemma-300m`: free, multilingual, runs on a laptop CPU,
no API key. Every vector the class needs is already in `cache/embeddings.json`, so the prepared
demo runs **offline with only numpy** (already in the course `.venv`).

```sh
cd session-04-embeddings/demo
python demo.py vectors      # one real vector: its numbers, the operations, its size, a search
python demo.py pairs        # similarity of hand-picked sentence pairs
python demo.py tour         # 10 prepared queries; press Enter between them
python demo.py eval         # recall@5 and MRR on 20 labelled queries
python demo.py eval 128     # same, with semantic vectors cut to 128 numbers
python demo.py dims "help me sleep"
python demo.py map          # writes map.svg (the catalogue squashed to 2D)
```

To type your own queries in class, install the embedding library once and run one query before
class so the model (about 1.2 GB) is downloaded:

```sh
uv pip install -r session-04-embeddings/demo/requirements.txt
python demo.py search "a teapot for one person"
```

New queries are added to the cache, so they also work offline afterwards.

## Results to expect (for the slides)

| Command | What you'll see |
|---|---|
| `vectors` | The tumbler as 768 numbers between −0.11 and 0.12 (316 near 0); length 1.000; tumbler vs flask dot = cosine = 0.596, distance 0.899; 3,072 bytes per vector, 120 KB for the catalogue; brute-force top 5 in about 3 µs |
| `pairs` | "Dog bites man" vs "Man bites dog" 0.96; "waterproof" vs "not waterproof" 0.89; English vs Hindi "Where is my parcel?" 0.76; unrelated sentences 0.29, not 0 |
| `tour` 1–4 | Semantic finds the tumbler, the kettle, the misspelt Darjeeling and the Hindi ginger tea; keyword finds coffee granules or nothing |
| `tour` 5–6 | SKUs: keyword is exact; semantic misses `BRW-054` (returns `BRW-053`, the next SKU) |
| `tour` 7 | "waterproof bag": **both** rank the jute bag that is "Not waterproof" first |
| `tour` 9 | "gift under 10 dollars": the $10 gift card and the $45 gift box; numbers need a filter |
| `tour` 10 | "return a damaged item": keyword returns nothing; semantic returns a jute bag at 0.16 |
| `eval` | recall@5 / MRR: keyword 0.56 / 0.57, semantic 0.95 / 0.88, plain hybrid 0.90 / 0.85, `weighted` (BM25 at half weight) 0.93 / 0.88, `routed` (SKU-shaped queries to BM25, the rest to semantic) 0.95 / 0.93. Plain fusion fixes the SKU misses but drags down descriptive queries; routing IDs to BM25 is best. Both tuned settings were chosen on these same 20 queries, so they're optimistic |
| `eval 128` | semantic recall@5 drops to 0.88 with vectors six times smaller |
