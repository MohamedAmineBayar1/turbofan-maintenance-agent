"""Hybrid retrieval over handbook chunks."""

import re
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from rank_bm25 import BM25Okapi

from tma.manual.ingest import HANDBOOK, chunks

MODEL = "BAAI/bge-small-en-v1.5"
CACHE = Path("data/index")


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def normalize(vectors):
    x = np.asarray(list(vectors), dtype=np.float32)
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class Index:
    def __init__(self, path=HANDBOOK, *, embedder=None, cache=None):
        if embedder is None:
            from fastembed import TextEmbedding

            embedder = TextEmbedding(MODEL, cache_dir=str(CACHE / "models"), threads=4)
            if cache is None:
                cache = CACHE / "handbook.joblib"
        self.embedder = embedder
        # Custom embedders are uncached unless given their own cache file.
        key = (
            1,
            MODEL,
            str(path.resolve()),
            path.stat().st_mtime_ns,
            path.stat().st_size,
        )
        if cache and cache.exists():
            saved, data = joblib.load(cache)
            if saved == key:
                self.chunks, self.skipped, self.bm25, self.dense = data
                return
        self.skipped = []
        self.chunks = list(chunks(path, skipped=self.skipped))
        texts = [c.text for c in self.chunks]
        self.bm25 = BM25Okapi([tokens(t) for t in texts])
        self.dense = normalize(embedder.embed(texts, batch_size=16))
        if cache:
            cache.parent.mkdir(exist_ok=True, parents=True)
            data = (self.chunks, self.skipped, self.bm25, self.dense)
            joblib.dump((key, data), cache)

    def rankings(self, query):
        if not query.strip():
            raise ValueError("A non-empty query is required")
        sparse = np.asarray(self.bm25.get_scores(tokens(query)))
        vector = normalize(self.embedder.query_embed(query))[0]
        dense = self.dense @ vector
        hybrid = np.zeros(len(self.chunks))
        for scores in (sparse, dense):
            order = np.argsort(-scores, kind="stable")
            # Unmatched chunks shouldn't gain sparse credit based on PDF order.
            if scores is sparse:
                order = order[sparse[order] > 0]
            hybrid[order] += 1 / (60 + np.arange(1, len(order) + 1))
        return {"bm25": sparse, "dense": dense, "hybrid": hybrid}

    def search(self, query, k=5):
        if k < 1:
            raise ValueError("k must be positive")
        scores = self.rankings(query)["hybrid"]
        return [
            {**asdict(self.chunks[i]), "score": float(scores[i])}
            for i in np.argsort(-scores, kind="stable")[:k]
        ]


@lru_cache(maxsize=1)
def default_index():
    return Index()


def search(query: str, k: int = 5) -> list[dict]:
    return default_index().search(query, k)
