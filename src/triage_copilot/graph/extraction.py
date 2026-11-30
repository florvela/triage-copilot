"""LLM-based entity/relation extraction to enrich the knowledge graph (T02/T03).

The LLM is injected (``generate_json``) and stubbed deterministically in tests, so the
pipeline runs without Ollama. Output is validated against a Pydantic schema; a malformed
response is logged and skipped rather than breaking ingestion. Every extracted node keeps a
``source_doc_id`` trace back to the chunk it came from, for citations.

Chunk size (T03): extraction chunks the document text with its own ``chunk_size`` (words),
independent of the retriever's chunking. Larger chunks mean fewer LLM calls but degraded
recall of entities near the start of the chunk; see docs/GRAPH_EXTRACTION_TUNING.md.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from pydantic import BaseModel, ValidationError

from triage_copilot.graph.ports import GraphEdge, GraphNode
from triage_copilot.graph.store import InMemoryGraphStore
from triage_copilot.investigation.models import Section
from triage_copilot.llm.client import LLMUnavailable
from triage_copilot.prompts.graph_extraction import (
    ENTITY_TYPES,
    GRAPH_EXTRACTION_SYSTEM,
    extraction_prompt,
)

logger = logging.getLogger(__name__)


class ExtractedEntity(BaseModel):
    name: str
    type: str
    description: str = ""


class ExtractedRelation(BaseModel):
    source: str
    target: str
    relation: str
    description: str = ""


class ExtractionResult(BaseModel):
    entities: list[ExtractedEntity] = []
    relations: list[ExtractedRelation] = []


def _normalize(name: str) -> str:
    return " ".join(name.strip().split()).lower()


def chunk_text_for_extraction(text: str, chunk_size: int) -> list[str]:
    """Split text into word windows of ``chunk_size`` for extraction (T03 parameter)."""
    words = text.split()
    if chunk_size <= 0 or len(words) <= chunk_size:
        return [text] if text.strip() else []
    return [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]


@dataclass
class GraphExtractor:
    """Extract entities/relations per chunk and upsert them into the graph store."""

    llm: object
    chunk_size: int = 1200
    reflection_iterations: int = 0  # T03: optional self-reflection passes (0 = single pass).
    calls: int = field(default=0, init=False)

    def extract(self, text: str) -> ExtractionResult:
        try:
            raw = self.llm.generate_json(extraction_prompt(text), system=GRAPH_EXTRACTION_SYSTEM)
            self.calls += 1
        except (LLMUnavailable, ValueError, KeyError, TypeError) as exc:
            logger.warning("graph extraction LLM failure: %s", exc)
            return ExtractionResult()
        try:
            result = ExtractionResult.model_validate(raw)
        except ValidationError as exc:
            logger.warning("graph extraction schema failure: %s", exc)
            return ExtractionResult()
        result.entities = [e for e in result.entities if e.type in ENTITY_TYPES and e.name.strip()]
        return result

    def enrich_document(
        self, store: InMemoryGraphStore, doc_id: str, text: str
    ) -> tuple[int, int]:
        """Extract from one document's text and upsert nodes/edges. Returns (nodes, edges)."""
        by_key: dict[str, ExtractedEntity] = {}
        relations: list[ExtractedRelation] = []
        for chunk in chunk_text_for_extraction(text, self.chunk_size):
            passes = 1 + max(0, self.reflection_iterations)
            for _ in range(passes):
                result = self.extract(chunk)
                for entity in result.entities:
                    by_key.setdefault(_normalize(entity.name), entity)
                relations.extend(result.relations)

        node_count = 0
        for key, entity in by_key.items():
            node_id = f"ent:{key}"
            store.upsert_node(
                GraphNode(
                    id=node_id,
                    type=entity.type,
                    label=entity.name.strip(),
                    attrs={"description": entity.description, "source_doc_id": doc_id},
                )
            )
            store.upsert_edge(
                GraphEdge(source=node_id, target=doc_id, relation="mentioned_in")
            )
            node_count += 1

        edge_count = 0
        for rel in relations:
            src, tgt = f"ent:{_normalize(rel.source)}", f"ent:{_normalize(rel.target)}"
            if src in {f"ent:{k}" for k in by_key} and tgt in {f"ent:{k}" for k in by_key}:
                store.upsert_edge(
                    GraphEdge(
                        source=src,
                        target=tgt,
                        relation=rel.relation.strip() or "related_to",
                        attrs={"source_doc_id": doc_id, "description": rel.description},
                    )
                )
                edge_count += 1
        return node_count, edge_count

    def enrich_corpus(self, store: InMemoryGraphStore, sections: list[Section]) -> dict[str, int]:
        docs: dict[str, list[str]] = {}
        for section in sections:
            docs.setdefault(section.metadata["doc_id"], []).append(section.text)
        nodes = edges = 0
        for doc_id, texts in docs.items():
            n, e = self.enrich_document(store, doc_id, "\n".join(texts))
            nodes += n
            edges += e
        return {"nodes": nodes, "edges": edges, "llm_calls": self.calls}
