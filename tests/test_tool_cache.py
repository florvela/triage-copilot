from app.adapters.local.tool_cache import ToolResultCache
from triage_copilot.investigation.tools import Tool


def _counter_tool(name: str, read_only: bool) -> tuple[Tool, dict]:
    calls = {"n": 0}

    def run(args):
        calls["n"] += 1
        return {"n": calls["n"]}

    tool = Tool(
        name=name,
        description="x",
        parameters={"type": "object", "properties": {}},
        destructive=not read_only,
        run=run,
        read_only=read_only,
    )
    return tool, calls


def test_read_only_tool_result_is_cached():
    tool, calls = _counter_tool("host_status", read_only=True)
    cache = ToolResultCache(ttl=60.0)
    cache.run(tool, {"host": "h1"})
    cache.run(tool, {"host": "h1"})
    assert calls["n"] == 1
    assert cache.hits == 1 and cache.misses == 1


def test_different_args_not_cached_together():
    tool, calls = _counter_tool("host_status", read_only=True)
    cache = ToolResultCache(ttl=60.0)
    cache.run(tool, {"host": "h1"})
    cache.run(tool, {"host": "h2"})
    assert calls["n"] == 2


def test_mutating_tool_never_cached():
    tool, calls = _counter_tool("block_ip", read_only=False)
    cache = ToolResultCache(ttl=60.0)
    cache.run(tool, {"ip": "1.1.1.1"})
    cache.run(tool, {"ip": "1.1.1.1"})
    assert calls["n"] == 2


def test_ttl_expiry_reexecutes():
    clock = {"t": 0.0}
    tool, calls = _counter_tool("host_status", read_only=True)
    cache = ToolResultCache(ttl=10.0, now=lambda: clock["t"])
    cache.run(tool, {"host": "h1"})
    clock["t"] = 11.0
    cache.run(tool, {"host": "h1"})
    assert calls["n"] == 2
