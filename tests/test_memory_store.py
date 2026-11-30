import time

from app.adapters.local.memory_store import ScratchpadMemory


def test_recall_returns_similar_prior_investigation(tmp_path):
    mem = ScratchpadMemory(tmp_path)
    mem.remember("alice", "inv1", "Brute force against IAM; blocked source IP", tecnicas=["T1110"])
    mem.remember("alice", "inv2", "Phishing email reported by user", tecnicas=["T1566"])
    hits = mem.recall("alice", "brute force IAM source IP", k=1)
    assert hits
    assert hits[0].investigation_id == "inv1"


def test_memory_is_isolated_between_users(tmp_path):
    mem = ScratchpadMemory(tmp_path)
    mem.remember("alice", "inv1", "Brute force against IAM; blocked source IP", tecnicas=["T1110"])
    # Bob shares no namespace with Alice and must not see her investigation.
    assert mem.recall("bob", "brute force IAM source IP") == []


def test_ttl_prunes_stale_memories(tmp_path):
    mem = ScratchpadMemory(tmp_path, ttl_seconds=0.01)
    mem.remember("alice", "inv1", "old finding about lateral movement")
    time.sleep(0.02)
    assert mem.recall("alice", "lateral movement") == []
