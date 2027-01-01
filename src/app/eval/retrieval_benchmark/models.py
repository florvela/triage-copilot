"""Embedding and re-ranking models, with a disk cache so a repeated experiment does not recompute."""

from __future__ import annotations

import gc
import hashlib
import pickle
import time
from pathlib import Path

import numpy as np


def _key(*parts: str) -> str:
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()


def _free() -> None:
    import torch

    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _dtype(spec: dict) -> dict:
    import torch

    return {"torch_dtype": torch.float16} if spec.get("fp16") and torch.cuda.is_available() else {}


class Models:
    def __init__(self, catalog: dict, cache_dir: Path):
        self.catalog, self.cache = catalog, cache_dir
        cache_dir.mkdir(parents=True, exist_ok=True)

    def embed(self, name: str, docs: list[str], queries: list[str]) -> tuple[np.ndarray, np.ndarray]:
        spec = self.catalog["embeddings"][name]
        groups = [(docs, spec.get("doc_prefix", "")), (queries, spec.get("query_prefix", ""))]
        paths = [self.cache / f"emb_{name}_{_key(spec['revision'], prefix, *texts)[:20]}.npy" for texts, prefix in groups]
        if not all(p.exists() for p in paths):
            from sentence_transformers import SentenceTransformer

            start = time.time()
            model = SentenceTransformer(spec["id"], revision=spec["revision"], model_kwargs=_dtype(spec))
            for (texts, prefix), path in zip(groups, paths):
                if not path.exists():
                    vectors = model.encode([prefix + t for t in texts], normalize_embeddings=True, batch_size=64, show_progress_bar=False)
                    np.save(path, vectors.astype("float32"))
            del model
            _free()
            print(f"  embeddings {name}: {len(docs)} chunks + {len(queries)} queries in {time.time() - start:.0f}s", flush=True)
        return np.load(paths[0]), np.load(paths[1])

    def rerank(self, name: str, pairs: set[tuple[str, str]]) -> dict[tuple[str, str], float]:
        """Score every (query, text) pair once; strategies share the scores."""
        spec = self.catalog["rerankers"][name]
        path = self.cache / f"rerank_{name}_{spec['revision'][:12]}.pkl"
        known = pickle.loads(path.read_bytes()) if path.exists() else {}
        todo = sorted((p for p in pairs if _key(*p) not in known), key=lambda p: (len(p[1]), p))
        if todo:
            from sentence_transformers import CrossEncoder

            start = time.time()
            # The bge models accept very long inputs; 512 tokens covers our chunks.
            # Raw logits for the rest: a half-precision sigmoid would create ties near 1.
            import torch

            original = name == "msmarco-minilm"
            extra = {} if original else {"max_length": 512}
            activation = {} if original else {"activation_fct": torch.nn.Identity()}
            model = CrossEncoder(spec["id"], revision=spec["revision"], automodel_args=_dtype(spec), **extra)
            for i in range(0, len(todo), 20000):
                part = todo[i : i + 20000]
                scores = model.predict(part, batch_size=64, show_progress_bar=False, **activation)
                known.update((_key(*p), float(s)) for p, s in zip(part, scores))
                path.write_bytes(pickle.dumps(known))
                print(f"  re-ranker {name}: {min(i + 20000, len(todo))}/{len(todo)} pairs, {time.time() - start:.0f}s", flush=True)
            del model
            _free()
        return {p: known[_key(*p)] for p in pairs}
