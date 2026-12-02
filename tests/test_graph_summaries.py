from triage_copilot.graph.communities import CommunityResult
from triage_copilot.graph.ports import GraphEdge, GraphNode
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.graph.summaries import rollup_summary, summarize_communities


class _StubLLM:
    def __init__(self):
        self.calls = 0

    def generate(self, prompt, system=None, temperature=0.2):
        self.calls += 1
        return f"summary-{self.calls}"


def _store():
    store = InMemoryGraphStore()
    for nid in ["a1", "a2", "b1"]:
        store.upsert_node(GraphNode(id=nid, type="TECHNIQUE", label=nid))
    store.upsert_edge(GraphEdge(source="a1", target="a2", relation="r"))
    return store


def _communities():
    return CommunityResult(assignments={"a1": 0, "a2": 0, "b1": 1}, method="stub")


def test_one_summary_per_community():
    llm = _StubLLM()
    summaries = summarize_communities(_store(), _communities(), llm, max_tokens=100)
    assert set(summaries) == {0, 1}
    assert summaries[0].text.startswith("summary-")


def test_cache_reused_when_community_unchanged():
    store, comms = _store(), _communities()
    llm = _StubLLM()
    first = summarize_communities(store, comms, llm, cache={})
    calls_after_first = llm.calls
    second = summarize_communities(store, comms, llm, cache=first)
    assert llm.calls == calls_after_first  # no regeneration
    assert second[0].text == first[0].text


def test_rollup_summarizes_leaf_summaries():
    llm = _StubLLM()
    leaves = summarize_communities(_store(), _communities(), llm)
    out = rollup_summary(leaves, llm)
    assert out.startswith("summary-")
