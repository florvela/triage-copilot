from triage_copilot.investigation.models import Chunk
from triage_copilot.rag.metadata_filter import allowed_ids, infer_tecnicas, version_rank


def _chunk(cid: str, tecnicas: list[str], fuente: str) -> Chunk:
    return Chunk(id=cid, text="x", metadata={"doc_id": cid, "tecnicas": tecnicas, "fuente": fuente})


def test_filter_by_technique():
    chunks = [_chunk("a", ["T1078.004"], "mitre"), _chunk("b", ["T1110.001"], "mitre")]
    assert allowed_ids(chunks, tecnicas=["T1078.004"]) == {"a"}


def test_filter_by_source():
    chunks = [_chunk("a", ["T1"], "mitre"), _chunk("b", ["T1"], "playbook")]
    assert allowed_ids(chunks, fuentes=["playbook"]) == {"b"}


def test_filter_combined_technique_and_source():
    chunks = [
        _chunk("a", ["T1078.004"], "mitre"),
        _chunk("b", ["T1078.004"], "playbook"),
        _chunk("c", ["T1110.001"], "playbook"),
    ]
    assert allowed_ids(chunks, tecnicas=["T1078.004"], fuentes=["playbook"]) == {"b"}


def test_filter_no_match_is_empty():
    chunks = [_chunk("a", ["T1078.004"], "mitre")]
    assert allowed_ids(chunks, tecnicas=["T9999"]) == set()


def test_infer_tecnicas_from_text():
    text = "The alert matches T1078.004 and possibly T1110; T1078.004 again."
    assert infer_tecnicas(text) == ["T1078.004", "T1110"]
    assert infer_tecnicas("no techniques here") == []


def test_version_rank():
    assert version_rank("ATT&CK v15") == 15.0
    assert version_rank("2.1") == 2.1
    assert version_rank("final") == 0.0
