import time

from triage_copilot.investigation.sandbox import run_tool_sandboxed
from triage_copilot.investigation.tools import Tool


def _tool(run) -> Tool:
    return Tool(name="t", description="d", parameters={}, destructive=False, run=run)


def test_normal_tool_returns_result():
    out = run_tool_sandboxed(_tool(lambda args: {"status": "simulated"}))
    assert out == {"status": "simulated"}


def test_slow_tool_is_aborted():
    def slow(args):
        time.sleep(0.5)
        return {"status": "simulated"}

    out = run_tool_sandboxed(_tool(slow), {}, timeout_s=0.05)
    assert out["status"] == "aborted"
    assert "timeout" in out["reason"]


def test_failing_tool_is_aborted():
    def boom(args):
        raise RuntimeError("kaboom")

    out = run_tool_sandboxed(_tool(boom))
    assert out["status"] == "aborted"
    assert "kaboom" in out["reason"]
