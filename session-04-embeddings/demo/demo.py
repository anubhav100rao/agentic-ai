"""Class 4 demo: keyword search vs semantic search vs hybrid, on a 40-product tea shop.

Usage (from this folder, with .venv active):

    python demo.py vectors               # what a vector is: its numbers, operations, storage, search
    python demo.py pairs                 # cosine similarity of hand-picked sentence pairs
    python demo.py search "your query"   # keyword | semantic | hybrid, side by side
    python demo.py tour                  # the prepared queries, one per Enter press
    python demo.py dims "your query"     # same search with 768, 256 and 128 dimensions
    python demo.py eval [dims]           # recall@5 and MRR on 20 labelled queries, incl. two tuned hybrids
    python demo.py map                   # write map.svg: the catalogue squashed to 2D

Embeddings come from google/embeddinggemma-300m, a free multilingual model that runs on a
laptop CPU (no API key). Every vector is cached in cache/embeddings.json, so the prepared demo
needs only numpy. A new query also needs `pip install fastembed` (first run downloads ~1.2 GB).
"""

import base64
import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache" / "embeddings.json"
MODEL = "google/embeddinggemma-300m"

# EmbeddingGemma is asymmetric: queries and documents get different prefixes (see its model card).
PREFIX = {
    "query": "task: search result | query: ",
    "doc": "title: none | text: ",
    "similarity": "task: sentence similarity | query: ",
}
CATALOG = json.loads((HERE / "catalog.json").read_text())

PAIRS = [
    ("The cat sat on the mat.", "A kitten was resting on the rug."),
    ("How do I cancel my order?", "I want to stop my purchase."),
    ("Dog bites man.", "Man bites dog."),
    ("I want to cancel my order.", "I don't want to cancel my order."),
    ("This bag is waterproof.", "This bag is not waterproof."),
    ("How do I cancel my subscription?", "How do I start a subscription?"),
    ("I sat on the river bank.", "I opened a bank account."),
    ("Where is my parcel?", "मेरा पार्सल कहाँ है?"),
    ("Quarterly tax filing deadline.", "Recipe for banana bread."),
]

TOUR = [
    ("Vocabulary mismatch", "something to keep my coffee hot on the way to work"),
    ("No shared words at all", "a way to boil water"),
    ("Typo", "darjeling"),
    ("Another language (Hindi: 'tea with ginger')", "अदरक वाली चाय"),
    ("Exact identifier", "TEA-016"),
    ("Exact identifier, again", "BRW-054"),
    ("Negation", "waterproof bag"),
    ("Negation again", "tea without caffeine"),
    ("Numbers and constraints", "gift under 10 dollars"),
    ("Nothing relevant exists", "how do I return a damaged item"),
]


# A tiny labelled test set: query -> the SKUs a shop assistant would call relevant.
GOLDEN = {
    "something to keep my coffee hot on the way to work": ["CUP-040", "FLK-041"],
    "a way to boil water": ["KET-050"],
    "darjeling": ["TEA-011"],
    "अदरक वाली चाय": ["TEA-016", "TEA-012"],
    "TEA-016": ["TEA-016"],
    "BRW-054": ["BRW-054"],
    "FOD-060": ["FOD-060"],
    "waterproof bag": ["ACC-070"],
    "tea without caffeine": ["TEA-013", "TEA-014", "TEA-016"],
    "biscuits without gluten": ["FOD-062"],
    "something for a tea lover's birthday": ["GFT-080"],
    "decaf": ["COF-032"],
    "moka pot": ["BRW-054"],
    "sweet treat to go with coffee": ["FOD-063", "FOD-061", "FOD-062"],
    "help me sleep": ["TEA-014", "TEA-013"],
    "matcha": ["TEA-018", "BRW-056"],
    "grind my own beans": ["BRW-055"],
    "cold coffee for summer": ["COF-033"],
    "picnic": ["ACC-072", "FLK-041"],
    "present that can be emailed": ["GFT-082"],
}


# ---------- embeddings, with a cache so the class demo needs no network ----------

def _load_cache():
    if CACHE.exists():
        raw = json.loads(CACHE.read_text())
        return {k: np.frombuffer(base64.b64decode(v), dtype=np.float32) for k, v in raw.items()}
    return {}


def _save_cache(cache):
    CACHE.parent.mkdir(exist_ok=True)
    raw = {k: base64.b64encode(v.astype(np.float32).tobytes()).decode() for k, v in sorted(cache.items())}
    CACHE.write_text(json.dumps(raw, indent=0, ensure_ascii=False))


def embed(texts, kind):
    texts = [PREFIX[kind] + t for t in texts]
    cache = _load_cache()
    missing = [t for t in dict.fromkeys(texts) if t not in cache]
    if missing:
        try:
            from fastembed import TextEmbedding
        except ImportError:
            raise SystemExit("This text isn't in the cache. Run `pip install fastembed` to embed it.")
        model = TextEmbedding(MODEL)
        for text, vector in zip(missing, model.embed(missing)):
            cache[text] = np.asarray(vector, dtype=np.float32)
        _save_cache(cache)
    return np.stack([cache[t] for t in texts])


def normalize(m):
    return m / np.linalg.norm(m, axis=-1, keepdims=True)


def doc_text(p):
    return f"{p['sku']} {p['name']}. {p['description']}"


# ---------- keyword search: BM25 in a few lines ----------

STOPWORDS = set("a an and are as at be but by do for from how i in is it its my of on or so "
                "that the this to was what with your".split())


def tokens(text):
    return [t for t in re.findall(r"\w+", text.lower()) if t not in STOPWORDS]


def bm25_scores(query, docs, k1=1.5, b=0.75):
    doc_tokens = [tokens(d) for d in docs]
    avg_len = sum(map(len, doc_tokens)) / len(doc_tokens)
    df = Counter(t for dt in doc_tokens for t in set(dt))
    n = len(docs)
    scores = []
    for dt in doc_tokens:
        tf = Counter(dt)
        s = 0.0
        for q in tokens(query):
            if q in tf:
                idf = math.log(1 + (n - df[q] + 0.5) / (df[q] + 0.5))
                s += idf * tf[q] * (k1 + 1) / (tf[q] + k1 * (1 - b + b * len(dt) / avg_len))
        scores.append(s)
    return np.array(scores)


# ---------- the three searches ----------

def keyword_search(query, k=5):
    scores = bm25_scores(query, [doc_text(p) for p in CATALOG])
    order = [i for i in np.argsort(-scores) if scores[i] > 0][:k]
    return [(i, scores[i]) for i in order]


def semantic_search(query, k=5, dims=None):
    docs = embed([doc_text(p) for p in CATALOG], "doc")
    q = embed([query], "query")[0]
    if dims:  # Matryoshka: keep the first `dims` numbers, then re-normalize
        docs, q = docs[:, :dims], q[:dims]
    sims = normalize(docs) @ normalize(q)
    order = np.argsort(-sims)[:k]
    return [(i, sims[i]) for i in order]


def hybrid_search(query, k=5, rrf_k=60, keyword_weight=1.0):
    """Reciprocal rank fusion: score = sum over lists of weight / (rrf_k + rank)."""
    fused = Counter()
    lists = ((keyword_weight, keyword_search(query, k=20)), (1.0, semantic_search(query, k=20)))
    for weight, results in lists:
        for rank, (i, _) in enumerate(results, start=1):
            fused[i] += weight / (rrf_k + rank)
    return fused.most_common(k)


SKU_PATTERN = re.compile(r"^[A-Z]{3}-\d{3}$", re.IGNORECASE)  # "BRW-054" or "brw-054"


def routed_search(query, k=5):
    """Hybrid by routing: queries that look like a SKU go to keyword search, the rest to semantic."""
    if SKU_PATTERN.match(query.strip()):
        return keyword_search(query, k)
    return semantic_search(query, k)


# ---------- printing ----------

def label(i, width=None):
    """Name and price; if too wide, shorten the name, never the price."""
    p = CATALOG[i]
    name, price = p["name"], f" (${p['price']:.2f})"
    if width and len(name) + len(price) > width:
        name = name[: width - len(price) - 1] + "…"
    return name + price


def column(results, fmt):
    rows = [f"{label(i, 38):<38} {fmt(s)}" for i, s in results]
    return rows or ["(no results)"]


def show_search(query):
    kw = column(keyword_search(query), lambda s: f"{s:5.2f}")
    se = column(semantic_search(query), lambda s: f"{s:5.2f}")
    hy = column(hybrid_search(query), lambda s: f"{s * 1000:5.1f}")
    width = 45
    print(f'\nQuery: "{query}"\n')
    print(f"{'KEYWORD (BM25 score)':<{width}}{'SEMANTIC (cosine)':<{width}}HYBRID (RRF ×1000)")
    print(f"{'-' * (width - 2):<{width}}{'-' * (width - 2):<{width}}{'-' * (width - 2)}")
    for row in range(5):
        cells = [c[row] if row < len(c) else "" for c in (kw, se, hy)]
        print("".join(f"{c:<{width}}" for c in cells))


def cmd_vectors():
    """Section 2 of the class: one real vector, the operations on it, how it's stored, how search works."""
    docs = embed([doc_text(p) for p in CATALOG], "doc")
    find = lambda word: next(i for i, p in enumerate(CATALOG) if word in p["name"].lower())
    t, f, h = find("tumbler"), find("flask"), find("honey")
    v = docs[t]

    print(f"\n1. A vector is a list of numbers. \"{CATALOG[t]['name']}\" as {MODEL} sees it:")
    print("   [" + ", ".join(f"{x:.3f}" for x in v[:6]) + f", ... {len(v) - 6} more]")
    print(f"   {len(v)} numbers, each between {v.min():.2f} and {v.max():.2f}. "
          f"{(np.abs(v) < 0.02).sum()} of them are close to 0. No single number means 'hot' or 'travel'.")

    print("\n2. Operations")
    print(f"   length (norm)        |v| = sqrt(sum of squares) = {np.linalg.norm(v):.3f}   (the model normalises to 1)")
    for name, j in (("vacuum flask", f), ("wildflower honey", h)):
        w = docs[j]
        print(f"   tumbler vs {name:<17} dot = {v @ w:.3f}   cosine = {v @ w / np.linalg.norm(v) / np.linalg.norm(w):.3f}"
              f"   distance = {np.linalg.norm(v - w):.3f}")
    print("   With length-1 vectors, dot product and cosine are the same number, and distance ranks the same way.")
    profile = normalize((docs[t] + docs[f]) / 2)  # a customer who bought both
    sims = docs @ profile
    sims[[t, f]] = -1  # recommend something they don't already have
    print(f"   average of tumbler and flask (a customer profile), nearest other product: {label(int(np.argmax(sims)))}")

    print("\n3. Storage")
    print(f"   one vector: {len(v)} x float32 (4 bytes) = {v.nbytes:,} bytes")
    print(f"   the catalogue: a {docs.shape[0]} x {docs.shape[1]} matrix = {docs.nbytes:,} bytes")
    print(f"   as float16: {docs.astype(np.float16).nbytes:,} bytes; as int8: {docs.shape[0] * docs.shape[1]:,} bytes")

    query = "something to keep my coffee hot on the way to work"
    q = embed([query], "query")[0]
    print(f"\n4. Brute-force search for \"{query}\"")
    scores = docs @ q  # one matrix-vector product: 40 scores at once
    for i in np.argsort(-scores)[:5]:
        print(f"   {scores[i]:.3f}  {label(i)}")
    start = time.perf_counter()
    for _ in range(1000):
        np.argsort(-(docs @ q))[:5]
    per_search = (time.perf_counter() - start) / 1000
    print(f"   {docs.shape[0] * docs.shape[1]:,} multiplications, {per_search * 1e6:.0f} microseconds per search.")
    print("   100 million products: 2,500,000 times the work. That's section 5.")


def cmd_pairs():
    flat = [t for pair in PAIRS for t in pair]
    vecs = normalize(embed(flat, "similarity"))
    print(f"\nCosine similarity, {MODEL}\n")
    for n, (a, b) in enumerate(PAIRS):
        sim = float(vecs[2 * n] @ vecs[2 * n + 1])
        print(f"{sim:5.2f}  {a:<36} | {b}")


def cmd_tour():
    for n, (title, query) in enumerate(TOUR, start=1):
        print(f"\n=== {n}. {title} ===")
        show_search(query)
        if n < len(TOUR) and sys.stdin.isatty():
            input("\n[Enter for the next query]")


def cmd_eval(dims=None):
    sku_index = {p["sku"]: i for i, p in enumerate(CATALOG)}
    methods = {"keyword": keyword_search, "semantic": lambda q, k: semantic_search(q, k, dims),
               "hybrid": hybrid_search,
               "weighted": lambda q, k: hybrid_search(q, k, keyword_weight=0.5),
               "routed": routed_search}
    if dims:
        print(f"\nSemantic search uses only the first {dims} dimensions.")
    totals = {m: [0.0, 0.0] for m in methods}
    print(f"\n{'query':<52}" + "".join(f"{m:>10}" for m in methods))
    print("first relevant result at rank (- = not in top 5)")
    for query, skus in GOLDEN.items():
        relevant = {sku_index[s] for s in skus}
        ranks = []
        for m, search in methods.items():
            found = [i for i, _ in search(query, k=5)]
            hits = [r for r, i in enumerate(found, start=1) if i in relevant]
            totals[m][0] += len(relevant & set(found)) / len(relevant)  # recall@5
            totals[m][1] += 1 / hits[0] if hits else 0  # reciprocal rank
            ranks.append(str(hits[0]) if hits else "-")
        print(f"{query[:50]:<52}" + "".join(f"{r:>10}" for r in ranks))
    n = len(GOLDEN)
    print(f"\n{'recall@5 (share of relevant items in top 5)':<52}" + "".join(f"{t[0] / n:>10.2f}" for t in totals.values()))
    print(f"{'MRR (1 / rank of first relevant, averaged)':<52}" + "".join(f"{t[1] / n:>10.2f}" for t in totals.values()))


def cmd_dims(query):
    full = [i for i, _ in semantic_search(query)]
    print(f'\nQuery: "{query}"')
    for dims in (768, 256, 128):
        results = semantic_search(query, dims=dims)
        same = len(set(full) & {i for i, _ in results})
        print(f"\n{dims} dimensions ({dims * 4} bytes per vector), {same}/5 same as full:")
        for i, s in results:
            print(f"   {s:5.2f}  {label(i)}")


def cmd_map():
    vecs = normalize(embed([doc_text(p) for p in CATALOG], "doc"))
    centered = vecs - vecs.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    xy = centered @ vt[:2].T  # PCA: the two directions with the most spread
    xy = (xy - xy.min(axis=0)) / (xy.max(axis=0) - xy.min(axis=0))
    colours = {"tea": "#2a9d8f", "coffee": "#8a5a44", "drinkware": "#457b9d", "brewing": "#e76f51",
               "food": "#e9c46a", "accessories": "#6d597a", "gifts": "#d62828"}
    w, h, pad = 1280, 720, 60
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="sans-serif">',
             f'<rect width="{w}" height="{h}" fill="white"/>',
             f'<text x="{pad}" y="32" font-size="18">40 products, {vecs.shape[1]} dimensions squashed to 2 (PCA)</text>']
    placed = []  # label boxes already drawn, so labels don't overlap
    points = [(pad + x * (w - 2 * pad - 340), pad + 20 + y * (h - 2 * pad - 20), p) for (x, y), p in zip(xy, CATALOG)]
    for cx, cy, p in sorted(points, key=lambda t: t[1]):
        name = re.sub(r"\s[\d.]+(g|kg|ml|L|%)$", "", p["name"].split(",")[0])
        c = colours[p["category"]]
        lx, ly, lw = cx + 9, cy + 4, 6.6 * len(name)
        while any(abs(ly - py) < 14 and lx < px + pw and px < lx + lw for px, py, pw in placed):
            ly += 14
        placed.append((lx, ly, lw))
        if ly != cy + 4:
            parts.append(f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{lx:.0f}" y2="{ly - 4:.0f}" stroke="#bbb"/>')
        parts.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="6" fill="{c}"/>')
        parts.append(f'<text x="{lx:.0f}" y="{ly:.0f}" font-size="12" fill="#333">{name}</text>')
    for n, (cat, c) in enumerate(colours.items()):
        parts.append(f'<circle cx="{w - 120}" cy="{70 + n * 22}" r="6" fill="{c}"/>')
        parts.append(f'<text x="{w - 108}" y="{74 + n * 22}" font-size="13">{cat}</text>')
    parts.append("</svg>")
    (HERE / "map.svg").write_text("\n".join(parts))
    print(f"Wrote map.svg. Only 2 of {vecs.shape[1]} directions are shown, so some neighbours will look far apart.")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
    elif args[0] == "vectors":
        cmd_vectors()
    elif args[0] == "pairs":
        cmd_pairs()
    elif args[0] == "search" and len(args) > 1:
        show_search(" ".join(args[1:]))
    elif args[0] == "tour":
        cmd_tour()
    elif args[0] == "dims" and len(args) > 1:
        cmd_dims(" ".join(args[1:]))
    elif args[0] == "eval" and (len(args) == 1 or args[1].isdigit()):
        cmd_eval(int(args[1]) if len(args) > 1 else None)
    elif args[0] == "map":
        cmd_map()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
