"""Partial-order planning (POP) for the investigator's subquestions.

A total order forces the subquestions to run one after another even when they are
independent. Partial-order planning records only the dependencies that actually matter and
leaves the rest unordered, so independent subquestions share a wave. The plan is grouped into
waves (dependency levels): every subquestion in a wave depends only on subquestions in
earlier waves, so a wave runs concurrently on the bounded executor and the next wave starts
once it finishes. With no declared dependencies — the default — there is a single wave and
every subquestion is independent.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import TypeVar

from triage_copilot.investigation.executor import run_bounded

T = TypeVar("T")
R = TypeVar("R")


def plan_waves(num_items: int, dependencies: Mapping[int, Sequence[int]] | None = None) -> list[list[int]]:
    """Group item indices into dependency waves (levels), earliest first.

    ``dependencies[i]`` lists the indices item ``i`` must wait for. Items with no dependency
    land in wave 0; each other item lands one level below its deepest dependency. Raises on an
    out-of-range reference or a dependency cycle.
    """
    deps: dict[int, list[int]] = {i: list(dict.fromkeys(dependencies.get(i, []))) if dependencies else [] for i in range(num_items)}
    level: dict[int, int] = {}

    def resolve(node: int, stack: set[int]) -> int:
        if node in level:
            return level[node]
        if node in stack:
            raise ValueError(f"dependency cycle at subquestion {node}")
        stack.add(node)
        depth = 0
        for parent in deps[node]:
            if not 0 <= parent < num_items:
                raise ValueError(f"subquestion {node} depends on out-of-range index {parent}")
            depth = max(depth, resolve(parent, stack) + 1)
        stack.discard(node)
        level[node] = depth
        return depth

    for i in range(num_items):
        resolve(i, set())
    waves: list[list[int]] = [[] for _ in range(max(level.values(), default=-1) + 1)]
    for i in range(num_items):
        waves[level[i]].append(i)
    return waves


def execute_waves(
    items: Sequence[T],
    worker: Callable[[T], R],
    dependencies: Mapping[int, Sequence[int]] | None = None,
    max_workers: int = 4,
) -> list[R]:
    """Run ``worker`` over ``items`` wave by wave, each wave concurrent, results index-aligned."""
    results: list[R] = [None] * len(items)  # type: ignore[list-item]
    for wave in plan_waves(len(items), dependencies):
        wave_results = run_bounded([items[i] for i in wave], worker, max_workers)
        for idx, res in zip(wave, wave_results):
            results[idx] = res
    return results
