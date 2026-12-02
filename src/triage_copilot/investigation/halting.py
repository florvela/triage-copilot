"""Early-stopping (halting) signals for the investigation loop.

The judge <-> investigator loop should stop when more iterations stop paying off, not only
on a fixed step count. ``has_converged`` detects marginal gain: when the best evidence score
barely improves between iterations, another retrieval round is unlikely to help, so the loop
halts. Hard limits (``max_iterations`` in config) always bound the loop regardless.
"""

from __future__ import annotations


def has_converged(best_scores: list[float], min_gain: float) -> bool:
    """True when the latest iteration improved the best score by less than ``min_gain``."""
    if len(best_scores) < 2:
        return False
    return (best_scores[-1] - best_scores[-2]) < min_gain
