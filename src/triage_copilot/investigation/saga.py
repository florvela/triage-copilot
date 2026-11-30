"""Sagas and compensating actions for reversible destructive remediation steps.

A destructive response action changes the world (disable a credential, block an IP, revoke
sessions, isolate a host). A saga pairs each such action with a compensating action that
undoes it. When a step applied later in the same run fails (its sandboxed tool aborted), the
destructive actions that *did* succeed are rolled back in reverse order — the saga pattern:
consistency without a blocking transaction. Every compensation is recorded in the audit sink.

All compensation here is SIMULATED through the mock tool registry; it never touches real
infrastructure. A production adapter would register real recovery tools under the same names.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field

from triage_copilot.investigation.approval import ActionOutcome
from triage_copilot.investigation.ports import AuditSink
from triage_copilot.investigation.sandbox import run_tool_sandboxed
from triage_copilot.investigation.tools import ToolRegistry

logger = logging.getLogger("triage_copilot.agents.remediator")


@dataclass(frozen=True)
class Compensation:
    """The compensating tool for a destructive action and how to derive its args."""

    tool: str
    map_args: Callable[[dict], dict]


# Each destructive action -> its compensating (recovery) action. The arg mapping carries the
# target of the original action across to its rollback.
COMPENSATIONS: dict[str, Compensation] = {
    "disable_credential": Compensation(
        "enable_credential",
        lambda a: {k: a[k] for k in ("principal", "credential_id") if k in a},
    ),
    "block_ip": Compensation("unblock_ip", lambda a: {"ip": a.get("ip", "")}),
    "revoke_sessions": Compensation("restore_sessions", lambda a: {"principal": a.get("principal", "")}),
    "isolate_host": Compensation("release_host", lambda a: {"host_id": a.get("host_id", "")}),
}


def compensation_for(tool: str) -> Compensation | None:
    return COMPENSATIONS.get(tool)


@dataclass
class _Applied:
    tool: str
    args: dict
    compensation: Compensation


@dataclass
class Saga:
    """Records successfully-applied destructive actions and can roll them back in reverse."""

    applied: list[_Applied] = field(default_factory=list)

    def record(self, tool: str, args: dict) -> None:
        comp = compensation_for(tool)
        if comp is not None:
            self.applied.append(_Applied(tool, dict(args), comp))

    def compensate(self, registry: ToolRegistry, audit: AuditSink, execution_id: str) -> list[ActionOutcome]:
        """Run each recorded compensation in reverse order (simulated), auditing each."""
        outcomes: list[ActionOutcome] = []
        for step in reversed(self.applied):
            comp = step.compensation
            tool = registry.get(comp.tool)
            args = comp.map_args(step.args)
            if tool is None:
                audit.log(
                    execution_id, "compensation_unavailable", tool=comp.tool, for_action=step.tool
                )
                outcomes.append(
                    ActionOutcome(
                        tool=comp.tool,
                        args=args,
                        status="compensation_failed",
                        reason=f"no compensating tool registered for {step.tool}",
                    )
                )
                continue
            result = run_tool_sandboxed(tool, args)
            logger.info("[%s] compensating %s -> %s %s", execution_id, step.tool, comp.tool, args)
            audit.log(
                execution_id, "action_compensated", tool=comp.tool, args=args, for_action=step.tool
            )
            outcomes.append(
                ActionOutcome(
                    tool=comp.tool,
                    args=args,
                    status="compensated",
                    reason=f"rollback of {step.tool}",
                    result=result,
                )
            )
        return outcomes


def _aborted(outcome: ActionOutcome) -> bool:
    return bool(outcome.result) and outcome.result.get("status") == "aborted"


def maybe_compensate(
    outcomes: list[ActionOutcome],
    registry: ToolRegistry,
    audit: AuditSink,
    execution_id: str,
) -> list[ActionOutcome]:
    """Roll back succeeded destructive actions when any applied action failed.

    No-op on the happy path (nothing aborted), so the default flow is unchanged: only an
    actual post-application failure triggers the compensating actions.
    """
    executed = [o for o in outcomes if o.status == "executed" and o.destructive]
    if not any(_aborted(o) for o in executed):
        return []
    saga = Saga()
    for outcome in executed:
        if not _aborted(outcome):
            saga.record(outcome.tool, outcome.args)
    if not saga.applied:
        return []
    logger.warning(
        "[%s] action failure detected; compensating %d applied action(s)",
        execution_id,
        len(saga.applied),
    )
    audit.log(execution_id, "saga_rollback", applied=len(saga.applied))
    return saga.compensate(registry, audit, execution_id)
