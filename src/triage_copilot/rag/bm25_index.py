from __future__ import annotations

import hashlib
import pickle
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from triage_copilot.investigation.models import Chunk

_TOKEN_RE = re.compile(r"[a-z0-9]+")
# Bump when tokenization changes so a stale cache is rebuilt instead of reused.
_TOKENIZER_VERSION = "1"


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _fingerprint(chunks: list[Chunk]) -> str:
    digest = hashlib.sha256()
    digest.update(_TOKENIZER_VERSION.encode("utf-8"))
    for chunk in chunks:
        digest.update(chunk.id.encode("utf-8"))
        digest.update(b"\x00")
        digest.update(chunk.text.encode("utf-8"))
        digest.update(b"\x00")
    return digest.hexdigest()


class BM25Index:
    def __init__(self, chunks: list[Chunk], cache_dir: str | None = ".cache") -> None:
        self._ids = [c.id for c in chunks]
        self._bm25 = self._load_or_build(chunks, cache_dir)

    def _load_or_build(self, chunks: list[Chunk], cache_dir: str | None) -> BM25Okapi:
        fingerprint = _fingerprint(chunks)
        cache_path = Path(cache_dir) / "bm25_index.pkl" if cache_dir else None

        if cache_path and cache_path.exists():
            try:
                cached = pickle.loads(cache_path.read_bytes())
                if cached.get("fingerprint") == fingerprint:
                    self._ids = cached["ids"]
                    return cached["bm25"]
            except (OSError, pickle.UnpicklingError, KeyError, EOFError):
                pass

        bm25 = BM25Okapi([tokenize(c.text) for c in chunks])

        if cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {"fingerprint": fingerprint, "ids": self._ids, "bm25": bm25}
            cache_path.write_bytes(pickle.dumps(payload))
        return bm25

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        scores = self._bm25.get_scores(tokenize(query))
        ranked = sorted(zip(self._ids, scores), key=lambda pair: pair[1], reverse=True)
        return [(doc_id, float(score)) for doc_id, score in ranked[:k]]
