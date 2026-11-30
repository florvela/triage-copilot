# ADR 0002 — Multimodal knowledge graph for incident artifacts

- Status: Accepted (decision: defer; not applicable to the current corpus)
- Context: Clase 6 — multimodal knowledge graphs (MMGraphRAG, mKG-RAG) join the amodal side
  (graph / semantic network) with the modal side (images / perception) in one structure
  (Barsalou's amodal vs perceptual systems).

## Context

A knowledge graph over the security corpus (ADR for T01, not yet built) would be an **amodal**
semantic network. Clase 6 asks whether the copilot should also attach **non-textual** incident
artifacts — screenshots, network diagrams, dashboard charts — as graph nodes, linking the
perceptual side to the semantic side as MMGraphRAG/mKG-RAG do.

The deciding fact is the corpus itself. Today it is **text with YAML front-matter** only: MITRE
ATT&CK pages, playbooks, runbooks and incident write-ups (`corpus/`). There are no images, diagrams
or binary artifacts to attach. Incident files describe events in prose; they do not carry packet
captures, screenshots or topology images.

## Decision

**Do not add a multimodal graph layer now.** It would introduce an image/embedding dependency
(CLIP-style encoder) and a binary-artifact ingestion path to represent data the corpus does not
contain, with no retrieval benefit today. The text-only amodal graph (T01) is the right first step.

## How it would integrate later (if artifacts appear)

Keep the extension purely additive behind the planned `GraphStorePort`, so adopting it does not
reshape the text graph:

- **Representation:** each artifact becomes a node of type `ARTIFACT` carrying a generated **textual
  description** (an LLM/caption or VLM description for the amodal index) and, optionally, a
  multimodal embedding for perceptual recall.
- **Edges:** `evidence_of` from the artifact node to its incident node; `depicts` to any
  technique/asset entities the description mentions, so the artifact joins the same neighbourhood
  expansion the text graph already uses.
- **Retrieval:** the artifact's textual description is indexed alongside text chunks (reusing the
  hybrid retriever), so a text query can surface an image artifact without a separate pipeline; the
  multimodal embedding is an optional second signal, not a requirement.
- **Guardrails:** an artifact description is untrusted external content and passes the same
  injection guard as corpus chunks before reaching an LLM.

## Trigger to reconsider

Adopt this when the corpus starts carrying real non-textual artifacts (ingested incident
screenshots, exported network diagrams, chart exports) that an analyst would cite as evidence.

## Consequences

- No new dependency or ingestion path today; the corpus stays text-only and local/free.
- The future path is specified and additive, so it is a later increment on `GraphStorePort`, not a
  rewrite.

## References

Clase 6, PDF pages 10–14 (amodal vs perceptual, Barsalou), page 30 (MMGraphRAG, mKG-RAG). Related:
Clase 6 T01 (text knowledge graph, the base this extends).
