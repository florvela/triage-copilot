"""Local corpus adapter: read markdown knowledge from disk and build a RagStore.

This is the dev/local implementation of the retrieval source — it parses the ``corpus/``
markdown files (playbooks, MITRE prose, runbooks, past incidents) and hands the parsed
sections to the library index builder. A production adapter under ``app/adapters/prod``
would read chunks from pgvector/OpenSearch instead, keeping the same contract.
"""

from __future__ import annotations

from pathlib import Path

from triage_copilot.config import Settings
from triage_copilot.graph.build import build_corpus_graph
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section
from triage_copilot.rag.indexing import RagStore, build_store

_FRONT_MATTER_DELIM = "---"


def _parse_front_matter(raw: str) -> tuple[dict, str]:
    lines = raw.splitlines()
    if not lines or lines[0].strip() != _FRONT_MATTER_DELIM:
        return {}, raw

    meta: dict = {}
    body_start = len(lines)
    for i in range(1, len(lines)):
        if lines[i].strip() == _FRONT_MATTER_DELIM:
            body_start = i + 1
            break
        if ":" in lines[i]:
            key, value = lines[i].split(":", 1)
            meta[key.strip()] = value.strip()

    if "tecnicas" in meta:
        meta["tecnicas"] = [t.strip() for t in meta["tecnicas"].split(",") if t.strip()]

    return meta, "\n".join(lines[body_start:])


def _split_sections(body: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    heading = ""
    buffer: list[str] = []

    def flush() -> None:
        text = "\n".join(buffer).strip()
        if text:
            sections.append((heading, text))

    for line in body.splitlines():
        if line.startswith("#"):
            flush()
            heading = line.lstrip("#").strip()
            buffer = []
        else:
            buffer.append(line)
    flush()
    return sections


def parse_document(path: Path) -> list[Section]:
    raw = path.read_text(encoding="utf-8")
    front, body = _parse_front_matter(raw)

    sections: list[Section] = []
    for page, (heading, text) in enumerate(_split_sections(body), start=1):
        sections.append(
            Section(
                text=f"{heading}\n{text}" if heading else text,
                metadata={
                    "doc_id": path.stem,
                    "documento": front.get("documento", path.stem),
                    "seccion": heading,
                    "pagina": page,
                    "version": front.get("version", ""),
                    # Document validity/generation dates from the front-matter, kept
                    # separate from the file's mtime (which is never used for freshness).
                    "created_date": front.get("created_date", ""),
                    "valid_until": front.get("valid_until", ""),
                    "fuente": front.get("fuente", ""),
                    "tecnicas": front.get("tecnicas", []),
                },
            )
        )
    return sections


def parse_corpus(corpus_dir: str | Path) -> list[Section]:
    corpus_path = Path(corpus_dir)
    sections: list[Section] = []
    for path in sorted(corpus_path.rglob("*.md")):
        sections.extend(parse_document(path))
    return sections


def load_store(
    settings: Settings, corpus_dir: str | Path = "corpus", cache_dir: str | None = ".cache"
) -> RagStore:
    """Parse the markdown corpus and build the retrieval store (local adapter)."""
    return build_store(parse_corpus(corpus_dir), settings, cache_dir=cache_dir)


def load_graph(corpus_dir: str | Path = "corpus") -> InMemoryGraphStore:
    """Build the knowledge graph from the corpus (deterministic, no LLM)."""
    return build_corpus_graph(parse_corpus(corpus_dir))
