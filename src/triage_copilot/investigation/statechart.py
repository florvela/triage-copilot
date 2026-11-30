"""Hierarchical statechart for the investigation flow (executable documentation).

The agent flow is a statechart, not a flat FSM: each main phase (a graph node) owns a set of
substates, and transitions are driven by explicit events — including the failure/edge events
(a blocked action, a tool timeout, inconsistent data) that would otherwise be scattered as ad
hoc branches. This module is the single source of truth for the state set; :mod:`graph` maps
each graph-driving phase 1:1 to a LangGraph node and validates the correspondence at build
time, so the statechart and the executable graph cannot silently drift apart.
"""

from __future__ import annotations

from enum import Enum


class Phase(str, Enum):
    """Main (top-level) states of the investigation."""

    PLANNING = "planning"
    INVESTIGATION = "investigation"
    JUDGEMENT = "judgement"
    REMEDIATION = "remediation"
    CLOSURE = "closure"  # logging / audit; runs inside the remediation node, terminal


# Hierarchical substates: the strategy/metric sub-states a phase moves through internally.
SUBSTATES: dict[Phase, tuple[str, ...]] = {
    Phase.PLANNING: ("decompose", "candidate_ranking"),
    Phase.INVESTIGATION: ("retrieve", "flag_screen"),
    Phase.JUDGEMENT: ("grounding", "classification", "low_confidence"),
    Phase.REMEDIATION: ("policy_gate", "pending_approval", "executed", "compensating"),
    Phase.CLOSURE: ("audit", "closure_note"),
}


class Event(str, Enum):
    """Events (triggers/guards) that drive transitions between phases."""

    PLAN_READY = "plan_ready"
    EVIDENCE_COLLECTED = "evidence_collected"
    EVIDENCE_WEAK = "evidence_weak"  # guard: below threshold and iterations/budget remain
    VERDICT_READY = "verdict_ready"
    ACTIONS_DONE = "actions_done"
    # Critical / edge events that must have an explicit transition, not an implicit fall-through.
    ACTION_BLOCKED = "action_blocked"  # policy-as-code blocked a destructive action
    TOOL_TIMEOUT = "tool_timeout"  # sandbox aborted a tool
    INCONSISTENT = "inconsistent"  # cross-verification / grounding found contradictions


# (from_phase, event, to_phase). A transition not listed here is undefined by design.
TRANSITIONS: tuple[tuple[Phase, Event, Phase], ...] = (
    (Phase.PLANNING, Event.PLAN_READY, Phase.INVESTIGATION),
    (Phase.INVESTIGATION, Event.EVIDENCE_COLLECTED, Phase.JUDGEMENT),
    (Phase.JUDGEMENT, Event.EVIDENCE_WEAK, Phase.INVESTIGATION),  # conditional loop (reinvestigate)
    (Phase.JUDGEMENT, Event.INCONSISTENT, Phase.JUDGEMENT),  # annotate and proceed, not crash
    (Phase.JUDGEMENT, Event.VERDICT_READY, Phase.REMEDIATION),
    (Phase.REMEDIATION, Event.ACTION_BLOCKED, Phase.CLOSURE),  # blocked -> logged, no execution
    (Phase.REMEDIATION, Event.TOOL_TIMEOUT, Phase.REMEDIATION),  # aborted -> compensate (saga)
    (Phase.REMEDIATION, Event.ACTIONS_DONE, Phase.CLOSURE),
)

# Each graph-driving phase maps 1:1 to a LangGraph node name. CLOSURE is a substate of the
# remediation node (logging/closure note), not a separate node, so it is not listed here.
NODE_FOR_PHASE: dict[str, str] = {
    Phase.PLANNING.value: "planner",
    Phase.INVESTIGATION.value: "investigator",
    Phase.JUDGEMENT.value: "judge",
    Phase.REMEDIATION.value: "remediator",
}

GRAPH_PHASES: tuple[str, ...] = tuple(NODE_FOR_PHASE)


def graph_node_names() -> list[str]:
    """The node names the graph must declare, in flow order."""
    return [NODE_FOR_PHASE[p] for p in GRAPH_PHASES]


def validate_graph_nodes(node_names: list[str]) -> None:
    """Assert the compiled graph's node set matches the statechart's graph-driving phases."""
    expected = set(graph_node_names())
    got = set(node_names)
    if expected != got:
        raise ValueError(
            f"graph nodes {sorted(got)} do not match statechart nodes {sorted(expected)}"
        )


def transitions_from(phase: Phase) -> list[tuple[Event, Phase]]:
    """Outgoing (event -> target) transitions declared for ``phase``."""
    return [(event, target) for src, event, target in TRANSITIONS if src == phase]
