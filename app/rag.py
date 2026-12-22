"""Small TF-IDF retriever over bible passages (swap for embeddings later)."""
import math
import re
from collections import Counter


def _tokens(text):
    return re.findall(r"[a-z']+", text.lower())


def retrieve(bible_text, query, k=4):
    chunks = [c.strip() for c in re.split(r"\n(?=\S)|\n(?=  \S)", bible_text) if c.strip()]
    docs = [Counter(_tokens(c)) for c in chunks]
    df = Counter(t for d in docs for t in d)
    terms = set(_tokens(query))
    scores = [sum(d[t] * math.log(len(docs) / df[t]) for t in terms if t in d) for d in docs]
    ranked = sorted(zip(scores, chunks), key=lambda x: -x[0])
    return [c for s, c in ranked[:k] if s > 0]
