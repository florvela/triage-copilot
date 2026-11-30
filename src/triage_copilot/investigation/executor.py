"""Bounded concurrent execution of I/O-bound tool calls.

Tools (RAG searches, remediation lookups, LLM calls) are the latency bottleneck of the
pipeline: each one waits on a retriever, a reranker or the local model. Running independent
calls one after another makes end-to-end latency their sum. ``run_bounded`` maps a worker
over a batch of inputs concurrently on a thread pool, capping how many calls are in flight at
once so only a bounded number hit the local backend (Ollama/llama3.1 saturates past a small
concurrency) while the rest queue. Results are returned aligned to the input order, so the
caller's aggregation stays deterministic regardless of which call finishes first.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import TypeVar

T = TypeVar("T")
R = TypeVar("R")


def run_bounded(items: Sequence[T], worker: Callable[[T], R], max_workers: int = 4) -> list[R]:
    """Map ``worker`` over ``items`` concurrently, at most ``max_workers`` calls in flight.

    The returned list is aligned to ``items`` (result ``i`` is ``worker(items[i])``). A single
    item, or ``max_workers <= 1``, runs inline without spawning threads, so the sequential path
    is the zero-overhead default and concurrency is strictly opt-in.
    """
    n = len(items)
    if n == 0:
        return []
    workers = min(max_workers, n)
    if workers <= 1:
        return [worker(item) for item in items]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(worker, items))
