from triage_copilot.rag.chunking import chunk_section
from triage_copilot.investigation.models import Section


def _section(n_words: int) -> Section:
    return Section(
        text=" ".join(f"w{i}" for i in range(n_words)),
        metadata={
            "doc_id": "d",
            "documento": "D",
            "seccion": "S",
            "pagina": 1,
            "version": "",
            "fuente": "mitre",
            "tecnicas": [],
        },
    )


def test_chunk_overlap_and_size():
    chunks = chunk_section(_section(500), max_tokens=200, overlap=60)
    assert len(chunks) >= 2
    assert all(len(c.text.split()) <= 200 for c in chunks)
    first = chunks[0].text.split()
    second = chunks[1].text.split()
    assert first[-60:] == second[:60]


def test_unique_ids():
    chunks = chunk_section(_section(500), 200, 60)
    assert len({c.id for c in chunks}) == len(chunks)


def test_short_section_single_chunk():
    assert len(chunk_section(_section(10), 200, 60)) == 1


def test_chunk_inherits_document_metadata():
    chunks = chunk_section(_section(500), max_tokens=200, overlap=60)
    assert len(chunks) >= 2
    for index, chunk in enumerate(chunks):
        # Document-level metadata is inherited; chunk-level metadata is added per chunk.
        assert chunk.metadata["doc_id"] == "d"
        assert chunk.metadata["fuente"] == "mitre"
        assert chunk.metadata["pagina"] == 1
        assert chunk.metadata["chunk_index"] == index
