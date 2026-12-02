"""Minimal spike: run a local GraphRAG variant (LightRAG) over a slice of the corpus (T18).

This is an evaluation runner, not part of the app or the test suite. It is guarded by a late
import: with LightRAG absent it prints install instructions and exits, so importing this module
never breaks anything. See docs/GRAPHRAG_VARIANTS.md for the comparison and decision.

Usage:
    pip install "lightrag-hku"           # or: fast-graphrag
    OLLAMA_MODEL=llama3.1:8b python -m app.eval.graphrag_spike
"""

from __future__ import annotations

from pathlib import Path


def _load_corpus_text(corpus_dir: str = "corpus", limit: int = 10) -> list[str]:
    paths = sorted(Path(corpus_dir).rglob("*.md"))[:limit]
    return [p.read_text(encoding="utf-8") for p in paths]


def run(corpus_dir: str = "corpus") -> int:
    try:
        from lightrag import LightRAG, QueryParam  # type: ignore
    except ImportError:
        print(
            "LightRAG not installed. This spike is optional.\n"
            "  pip install lightrag-hku\n"
            "Then point its LLM/embeddings at the local Ollama endpoint and re-run.\n"
            "See docs/GRAPHRAG_VARIANTS.md for the comparison vs the in-house GraphStorePort."
        )
        return 1

    docs = _load_corpus_text(corpus_dir)
    rag = LightRAG(working_dir="./.lightrag_spike")
    for text in docs:
        rag.insert(text)
    answer = rag.query(
        "Which techniques relate to valid cloud accounts and how are they mitigated?",
        param=QueryParam(mode="hybrid"),
    )
    print(answer)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(run())
