"""Code-first flow DSL: declare the agent pipeline as data, not imperative wiring.

The planner -> investigator -> judge -> remediator flow (with the judge's conditional loop back
to the investigator) is expressed as a declarative :class:`FlowSpec` that round-trips to JSON
(``config/flow.json``). This is the "flows as explicit contracts" idea: the topology is
versionable data a reviewer can read, and :func:`validate_flow` checks it against the statechart
(the single source of truth for phases/transitions) so the declared flow and the executable graph
cannot drift. It is advisory and additive — it documents and validates the flow; the orchestrator
and the LangGraph builder stay the executors.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from triage_copilot.investigation.statechart import (
    NODE_FOR_PHASE,
    TRANSITIONS,
    Event,
    Phase,
    graph_node_names,
)


@dataclass
class FlowStep:
    """One node of the flow: an agent plus where control goes next.

    ``next`` is the unconditional successor (or ``None`` to end). ``on`` maps a statechart event
    name to a target step, modelling conditional edges (e.g. the judge looping back on weak
    evidence vs proceeding to remediation).
    """

    name: str
    agent: str
    next: str | None = None
    on: dict[str, str] = field(default_factory=dict)
    description: str = ""


@dataclass
class FlowSpec:
    name: str
    entry: str
    steps: list[FlowStep] = field(default_factory=list)

    def step(self, name: str) -> FlowStep | None:
        return next((s for s in self.steps if s.name == name), None)

    def to_dict(self) -> dict:
        return {"name": self.name, "entry": self.entry, "steps": [asdict(s) for s in self.steps]}

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


def flow_from_dict(data: dict) -> FlowSpec:
    steps = [
        FlowStep(
            name=s["name"],
            agent=s["agent"],
            next=s.get("next"),
            on=dict(s.get("on", {})),
            description=s.get("description", ""),
        )
        for s in data.get("steps", [])
    ]
    return FlowSpec(name=data["name"], entry=data["entry"], steps=steps)


def load_flow(path: str | Path) -> FlowSpec:
    return flow_from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


# The default flow, declared as data. Agent names are the statechart's graph nodes; the judge's
# conditional edges use statechart event names.
DEFAULT_FLOW = FlowSpec(
    name="triage",
    entry="planner",
    steps=[
        FlowStep("planner", "planner", next="investigator", description="decompose the alert"),
        FlowStep("investigator", "investigator", next="judge", description="retrieve evidence (RAG)"),
        FlowStep(
            "judge",
            "judge",
            on={
                Event.EVIDENCE_WEAK.value: "investigator",  # reinvestigate
                Event.VERDICT_READY.value: "remediator",
            },
            description="ground + classify the evidence",
        ),
        FlowStep("remediator", "remediator", next=None, description="propose + gate response actions"),
    ],
)


def validate_flow(spec: FlowSpec) -> list[str]:
    """Return a list of problems with ``spec`` (empty = valid).

    Checks: the entry exists; every ``next``/``on`` target names a real step; the agent set
    matches the statechart's graph nodes; and each conditional ``on`` edge corresponds to a
    declared statechart transition (so the DSL cannot invent flows the state model forbids).
    """
    issues: list[str] = []
    names = {s.name for s in spec.steps}
    if spec.entry not in names:
        issues.append(f"entry '{spec.entry}' is not a declared step")

    valid_events = {e.value for e in Event}
    phase_by_node = {node: phase for phase, node in NODE_FOR_PHASE.items()}
    declared_transitions = {(src.value, ev.value, dst.value) for src, ev, dst in TRANSITIONS}

    for s in spec.steps:
        if s.next is not None and s.next not in names:
            issues.append(f"step '{s.name}' points next to unknown step '{s.next}'")
        for event, target in s.on.items():
            if event not in valid_events:
                issues.append(f"step '{s.name}' uses unknown event '{event}'")
            if target not in names:
                issues.append(f"step '{s.name}' routes event '{event}' to unknown step '{target}'")
            # If both ends map to statechart phases, require the transition to be declared there.
            src_phase = phase_by_node.get(s.agent)
            dst_phase = phase_by_node.get(spec.step(target).agent) if spec.step(target) else None
            if src_phase and dst_phase and event in valid_events:
                if (src_phase, event, dst_phase) not in declared_transitions:
                    issues.append(
                        f"edge {s.name} --{event}--> {target} is not a statechart transition"
                    )

    agents = {s.agent for s in spec.steps}
    expected = set(graph_node_names())
    if agents != expected:
        issues.append(f"flow agents {sorted(agents)} do not match statechart nodes {sorted(expected)}")
    return issues


def main() -> None:
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else None
    spec = load_flow(path) if path else DEFAULT_FLOW
    issues = validate_flow(spec)
    print(spec.to_json())
    if issues:
        print("\ninvalid flow:", file=sys.stderr)
        for issue in issues:
            print(f"  - {issue}", file=sys.stderr)
        sys.exit(1)
    print("\nflow valid")


if __name__ == "__main__":
    main()
