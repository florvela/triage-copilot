from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.tool_discovery import discover_tools, discovery_registry


def test_discovery_returns_most_relevant_tool_first():
    matches = discover_tools(build_default_registry(), "block a malicious source IP at the firewall", k=1)
    assert matches
    assert matches[0].tool.name == "block_ip"


def test_discovery_excludes_irrelevant_tools():
    # Only the top-k relevant tools reach the context; unrelated ones stay out.
    matches = discover_tools(build_default_registry(), "isolate an infected host from the network", k=2)
    names = {m.tool.name for m in matches}
    assert "isolate_host" in names
    assert len(names) == 2
    assert "disable_credential" not in names


def test_discovery_registry_contains_only_top_k():
    registry = discovery_registry(build_default_registry(), "disable a compromised credential", k=2)
    assert "disable_credential" in registry.names()
    assert len(registry.names()) <= 2
