from triage_copilot.graph.communities import detect_communities
from triage_copilot.graph.ports import GraphEdge, GraphNode
from triage_copilot.graph.store import InMemoryGraphStore


def _two_clusters():
    store = InMemoryGraphStore()
    for nid in ["a1", "a2", "a3", "b1", "b2", "b3"]:
        store.upsert_node(GraphNode(id=nid, type="TECHNIQUE", label=nid))
    # Two dense triangles, no edge between them.
    for s, t in [("a1", "a2"), ("a2", "a3"), ("a1", "a3")]:
        store.upsert_edge(GraphEdge(source=s, target=t, relation="r"))
    for s, t in [("b1", "b2"), ("b2", "b3"), ("b1", "b3")]:
        store.upsert_edge(GraphEdge(source=s, target=t, relation="r"))
    return store


def test_tightly_connected_nodes_share_community():
    result = detect_communities(_two_clusters(), seed=42)
    a = {result.assignments[n] for n in ["a1", "a2", "a3"]}
    b = {result.assignments[n] for n in ["b1", "b2", "b3"]}
    assert len(a) == 1 and len(b) == 1
    assert a != b  # the two clusters are separated


def test_partition_is_reproducible():
    first = detect_communities(_two_clusters(), seed=42).assignments
    second = detect_communities(_two_clusters(), seed=42).assignments
    assert first == second


def test_community_persisted_on_nodes():
    store = _two_clusters()
    detect_communities(store, seed=42)
    assert all("community" in n.attrs for n in store.nodes())
