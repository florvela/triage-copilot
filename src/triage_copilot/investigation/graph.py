"""LangGraph orchestration engine (opt-in via ``orchestration.engine = "langgraph"``).

The default linear orchestrator drives the planner -> investigator -> judge -> remediator
flow imperatively. This module expresses the same flow as an explicit LangGraph state graph:
a typed ``AgentState`` shared across the run, one node per agent, a conditional edge governed
by the judge (reinvestigate vs remediate) and a checkpointer that persists the thread state
when a destructive action is left pending human approval.

The agents and the heavy helpers are reused verbatim from the linear orchestrator — the graph
only rewires the control flow, it does not reimplement the work. LangGraph is an optional
dependency; :func:`run_graph_investigation` raises ``LangGraphUnavailable`` when it is missing
so the caller can fall back to the linear engine with a clear message.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any, TypedDict

from triage_copilot.agents.investigator import Investigator, build_context, format_citation
from triage_copilot.agents.judge import Judge, finalize_decision
from triage_copilot.agents.planner import Plan, Planner
from triage_copilot.config import PipelineConfig
from triage_copilot.investigation import orchestrator as orch
from triage_copilot.investigation.budget import Budget
from triage_copilot.investigation.halting import has_converged
from triage_copilot.investigation.models import ReActStep
from triage_copilot.investigation.ports import AuditSink, ReportCallback
from triage_copilot.investigation.statechart import NODE_FOR_PHASE, Phase, validate_graph_nodes
from triage_copilot.investigation.tools import ToolRegistry
from triage_copilot.llm.client import LocalLLM
from triage_copilot.llm.metering import MeteredLLM
from triage_copilot.prompts.report import missing_evidence_section
from triage_copilot.rag.hybrid import ScoredChunk
from triage_copilot.rag.query_transform import QueryTransformer
from triage_copilot.validation.grounding import enforce_grounding
from triage_copilot.validation.injection_guard import InjectionGuard

logger = logging.getLogger(__name__)
_investigator_log = logging.getLogger("triage_copilot.agents.investigator")
_judge_log = logging.getLogger("triage_copilot.agents.judge")

# Graph node names come from the statechart (one node per graph-driving phase), so the
# executable graph and the state model stay in lockstep.
NODE_PLANNER = NODE_FOR_PHASE[Phase.PLANNING.value]
NODE_INVESTIGATOR = NODE_FOR_PHASE[Phase.INVESTIGATION.value]
NODE_JUDGE = NODE_FOR_PHASE[Phase.JUDGEMENT.value]
NODE_REMEDIATOR = NODE_FOR_PHASE[Phase.REMEDIATION.value]


class LangGraphUnavailable(RuntimeError):
    """Raised when the LangGraph engine is selected but the package is not installed."""


class AgentState(TypedDict, total=False):
    """State shared between graph nodes for one investigation (one thread).

    It carries only the data that flows between agents; the concrete dependencies (store,
    LLM, audit sink, ...) are captured by the node closures, not serialized into the state.
    """

    alert: dict
    plan: Plan
    anchor: str
    anchor_from_start: bool
    remediation_queries: list[str]
    collected: list[ScoredChunk]
    flagged_total: int
    iterations: int
    best_history: list[float]
    route: str
    report: str
    context: str
    citations: list[str]
    grounded: bool
    grounded_reason: str
    classification: Any
    actions: list
    closure: str
    trace: list[ReActStep]


def _planner_node(deps: dict) -> Any:
    def node(state: AgentState) -> AgentState:
        alert = state["alert"]
        planner: Planner = deps["planner"]
        audit: AuditSink = deps["audit"]
        execution_id: str = deps["execution_id"]
        plan = planner.plan(alert)
        anchor = orch._event_anchor(alert)
        audit.log(
            execution_id,
            "plan_created",
            needs_retrieval=plan.needs_retrieval,
            subquestions=len(plan.subquestions),
            tecnicas=plan.tecnicas,
        )
        return {
            "plan": plan,
            "anchor": anchor,
            "anchor_from_start": not plan.tecnicas,
            "remediation_queries": list(plan.remediation),
            "collected": [],
            "flagged_total": 0,
            "iterations": 0,
            "best_history": [],
            "trace": [
                ReActStep(
                    agent="planner",
                    thought="decompose the alert into retrieval queries",
                    action="plan",
                    observation=f"{len(plan.subquestions)} subquestions, needs_retrieval={plan.needs_retrieval}",
                )
            ],
        }

    return node


def _investigator_node(deps: dict) -> Any:
    def node(state: AgentState) -> AgentState:
        cfg: PipelineConfig = deps["cfg"]
        investigator: Investigator = deps["investigator"]
        audit: AuditSink = deps["audit"]
        execution_id: str = deps["execution_id"]
        plan: Plan = state["plan"]
        collected = list(state.get("collected", []))
        trace = list(state.get("trace", []))
        flagged_total = state.get("flagged_total", 0)
        tec = plan.tecnicas or None
        results = orch._run_subquestions(
            investigator, plan, state["anchor"], state["anchor_from_start"], cfg
        )
        for question, (query, evidence) in zip(plan.subquestions, results):
            _investigator_log.info("[%s]   query: %r (filter tecnicas=%s)", execution_id, query, tec)
            orch._record_flagged(audit, execution_id, evidence.flagged, "investigation")
            flagged_total += len(evidence.flagged)
            collected.extend(evidence.scored)
            trace.append(orch._investigator_step(question, tec, len(evidence.scored), evidence.top_score))
        return {
            "collected": collected,
            "flagged_total": flagged_total,
            "iterations": state.get("iterations", 0) + 1,
            "trace": trace,
        }

    return node


def _judge_node(deps: dict) -> Any:
    """Decide whether to reinvestigate or proceed, and on the final pass build the report."""

    def node(state: AgentState) -> AgentState:
        cfg: PipelineConfig = deps["cfg"]
        llm: LocalLLM = deps["llm"]
        meter: MeteredLLM = deps["meter"]
        judge: Judge = deps["judge"]
        planner: Planner = deps["planner"]
        audit: AuditSink = deps["audit"]
        execution_id: str = deps["execution_id"]
        alert = state["alert"]
        collected: list[ScoredChunk] = state.get("collected", [])
        trace = list(state.get("trace", []))
        best_history = list(state.get("best_history", []))

        best_score = max((item.score for item in collected), default=0.0)
        have_evidence = any(item.score >= cfg.evidence.min_rerank_score for item in collected)
        budget = Budget(cfg.orchestration.max_llm_calls, cfg.orchestration.max_total_ms)
        budget_reason = budget.exceeded(meter.stats.calls, meter.stats.total_ms)
        best_history.append(best_score)
        converged = has_converged(best_history, cfg.orchestration.min_gain)
        at_limit = state.get("iterations", 0) >= cfg.orchestration.max_iterations

        if not have_evidence and not at_limit and budget_reason is None and not converged:
            audit.log(execution_id, "replanning", iteration=state.get("iterations", 0))
            return {"route": "reinvestigate", "plan": planner.replan(alert), "best_history": best_history}
        if budget_reason is not None:
            audit.log(execution_id, "halted", reason="budget", detail=budget_reason)
        elif converged and not have_evidence:
            audit.log(execution_id, "halted", reason="converged")

        # Terminal pass: remediation retrieval, evidence selection, report, grounding, rubric.
        remediation_collected: list[ScoredChunk] = []
        investigator: Investigator = deps["investigator"]
        for question in state.get("remediation_queries", []):
            anchor = state["anchor"]
            query = f"{question} {anchor}".strip() if anchor else question
            evidence = investigator.investigate(query, fuentes=["playbook", "runbook"])
            orch._record_flagged(audit, execution_id, evidence.flagged, "remediation")
            remediation_collected.extend(evidence.scored)

        reserve = min(2, cfg.retrieval.top_final)
        best_remediation = orch._dedup_top(remediation_collected, reserve)
        reserved_ids = {item.chunk.id for item in best_remediation}
        best_investigation = [
            item for item in orch._dedup_top(collected, cfg.retrieval.top_final)
            if item.chunk.id not in reserved_ids
        ]
        slots_left = cfg.retrieval.top_final - len(best_remediation)
        best = sorted(best_remediation + best_investigation[:slots_left], key=lambda s: s.score, reverse=True)
        context = build_context(best)
        citations = [format_citation(item.chunk) for item in best]
        audit.log(
            execution_id,
            "evidence_selected",
            doc_ids=[item.chunk.doc_id for item in best],
            chunk_ids=[item.chunk.id for item in best],
            remediation=len(best_remediation),
        )

        report = orch._write_report(llm, alert, context)
        verdict = enforce_grounding(report, context, judge)
        trace.append(
            ReActStep(
                agent="judge",
                thought="check whether the report's facts are supported by the evidence",
                action="assess_grounding",
                observation=f"grounded={verdict.grounded}, confidence={verdict.confidence:.2f}",
            )
        )
        proposed = judge.classify(alert, report, context, citations)
        classification = finalize_decision(proposed, cfg.judge.min_confidence, cfg.judge.min_coverage)
        if classification.decision.value == "inconclusive":
            report = report + "\n\n" + missing_evidence_section(classification.missing_evidence)
        audit.log(
            execution_id,
            "classified",
            decision=classification.decision.value,
            proposed_decision=proposed.decision.value,
            confidence=classification.confidence,
            criteria_scores=classification.criteria_scores,
        )
        trace.append(
            ReActStep(
                agent="judge",
                thought="score the evidence against the rubric and propose a triage decision",
                action="classify",
                observation=f"decision={classification.decision.value}, confidence={classification.confidence:.2f}",
            )
        )
        report = orch._moderate(report, audit, execution_id, "report")
        return {
            "route": "remediate",
            "report": report,
            "context": context,
            "citations": citations,
            "grounded": verdict.grounded,
            "grounded_reason": verdict.reason,
            "classification": classification,
            "best_history": best_history,
            "trace": trace,
            "_confidence": verdict.confidence,
        }

    return node


def _remediator_node(deps: dict) -> Any:
    def node(state: AgentState) -> AgentState:
        llm: LocalLLM = deps["llm"]
        tools: ToolRegistry | None = deps["tools"]
        approver = deps["approver"]
        audit: AuditSink = deps["audit"]
        execution_id: str = deps["execution_id"]
        on_report: ReportCallback | None = deps["on_report"]
        alert = state["alert"]
        report = state["report"]
        trace = list(state.get("trace", []))

        if on_report is not None:
            on_report(report, state.get("grounded", False), state.get("grounded_reason", ""))
        actions = orch._remediate(
            alert, report, llm, tools, approver, audit, execution_id, state.get("_confidence", 1.0)
        )
        trace.extend(orch._remediator_steps(actions))
        closure = ""
        if tools is not None:
            closure = orch._write_closure(llm, alert, report, actions)
            closure = orch._moderate(closure, audit, execution_id, "closure") if closure else closure
        return {"actions": actions, "closure": closure, "trace": trace}

    return node


def _route_after_judge(state: AgentState) -> str:
    """Conditional edge governed by the judge's verdict: loop back or move to remediation."""
    return state.get("route", "remediate")


def build_investigation_graph(deps: dict):
    """Compile the LangGraph state graph wiring the four agents, with a checkpointer."""
    try:
        from langgraph.checkpoint.memory import MemorySaver
        from langgraph.graph import END, START, StateGraph
    except ImportError as exc:  # pragma: no cover - exercised only without the optional dep
        raise LangGraphUnavailable(
            "orchestration.engine='langgraph' requires the 'langgraph' package: "
            "pip install -r requirements-langgraph.txt"
        ) from exc

    graph = StateGraph(AgentState)
    graph.add_node(NODE_PLANNER, _planner_node(deps))
    graph.add_node(NODE_INVESTIGATOR, _investigator_node(deps))
    graph.add_node(NODE_JUDGE, _judge_node(deps))
    graph.add_node(NODE_REMEDIATOR, _remediator_node(deps))
    # Fail loudly if the graph nodes and the statechart's phases ever drift apart.
    validate_graph_nodes([NODE_PLANNER, NODE_INVESTIGATOR, NODE_JUDGE, NODE_REMEDIATOR])

    graph.add_edge(START, NODE_PLANNER)
    graph.add_edge(NODE_PLANNER, NODE_INVESTIGATOR)
    graph.add_edge(NODE_INVESTIGATOR, NODE_JUDGE)
    graph.add_conditional_edges(
        NODE_JUDGE,
        _route_after_judge,
        {"reinvestigate": NODE_INVESTIGATOR, "remediate": NODE_REMEDIATOR},
    )
    graph.add_edge(NODE_REMEDIATOR, END)
    return graph.compile(checkpointer=MemorySaver())


def run_graph_investigation(
    alert: dict,
    store,
    reranker,
    llm: LocalLLM,
    cfg: PipelineConfig,
    guard: InjectionGuard,
    audit: AuditSink,
    tools: ToolRegistry | None = None,
    approver=None,
    on_report: ReportCallback | None = None,
) -> orch.InvestigationResult:
    """LangGraph-driven investigation. Mirrors :func:`investigate_alert`'s contract."""
    execution_id = uuid.uuid4().hex[:12]
    logger.info(
        "[%s] investigating alert (langgraph engine) severity=%s mitre=%s",
        execution_id,
        alert.get("severity"),
        alert.get("mitre_techniques"),
    )
    meter = MeteredLLM(llm)
    transformer = QueryTransformer(cfg.query_transform, meter) if cfg.query_transform.enabled else None
    deps = {
        "cfg": cfg,
        "llm": meter,
        "meter": meter,
        "guard": guard,
        "audit": audit,
        "tools": tools,
        "approver": approver,
        "on_report": on_report,
        "execution_id": execution_id,
        "planner": Planner(meter),
        "investigator": Investigator(store, reranker, cfg, guard, transformer=transformer),
        "judge": Judge(meter),
    }
    app = build_investigation_graph(deps)
    # thread_id scopes the checkpointer: the state is persisted under this id, so a run that
    # leaves a destructive action pending approval can be resumed on the same thread.
    config = {"configurable": {"thread_id": execution_id}}
    final: AgentState = app.invoke({"alert": alert}, config=config)

    classification = final.get("classification")
    audit.log(
        execution_id,
        "completed",
        used_retrieval=True,
        grounded=final.get("grounded", False),
        flagged=final.get("flagged_total", 0),
        citations=len(final.get("citations", [])),
        actions=len(final.get("actions", [])),
        llm_calls=meter.stats.calls,
        engine="langgraph",
    )
    return orch.InvestigationResult(
        report=final.get("report", ""),
        grounded=final.get("grounded", False),
        grounded_reason=final.get("grounded_reason", ""),
        citations=final.get("citations", []),
        iterations=final.get("iterations", 0),
        used_retrieval=True,
        flagged_chunks=final.get("flagged_total", 0),
        execution_id=execution_id,
        actions=final.get("actions", []),
        closure=final.get("closure", ""),
        llm_calls=meter.stats.calls,
        llm_ms=meter.stats.total_ms,
        react_trace=final.get("trace", []),
        classification=classification,
    )
