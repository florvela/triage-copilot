# Prompting vs RAG vs fine-tuning (per component)

Design note justifying why this system lives on the **inference** side of the quadrant (external
knowledge + frozen model), reserving fine-tuning for stable, narrow documentation.

## Decision matrix (by corpus / component)

| Source / component | Temporal volatility | Needs citations | Technique chosen | Why |
| --- | --- | --- | --- | --- |
| MITRE ATT&CK prose | changes between ATT&CK releases | yes | **RAG** | refreshes with a new corpus drop, no retraining; citations are traceable to `doc_id` |
| Response playbooks | edited as SOC practice evolves | yes | **RAG** | operational guidance must reflect the current playbook, not a snapshot baked into weights |
| Runbooks | occasional edits | yes | **RAG** | same as playbooks; short, cite-able |
| Historical incidents | append-only, grows over time | yes | **RAG** | new incidents are just new documents in the index |
| Output format / JSON contract | fixed | no | **Prompting** | enforced by the system prompt + schema validation, no knowledge needed |
| Routing / planning behavior | fixed | no | **Prompting** | the planner's decomposition is a prompt, not learned knowledge |
| (hypothetical) stable report house-style | very stable | no | eventual **fine-tuning** | only worth it if the style never changes and prompt tokens become the bottleneck |

## Questions that need no retrieval

The planner emits `needs_retrieval`. It is set to false (adaptive gate) when the alert can be
resolved from the alert fields and the model's own knowledge, e.g.:

- "Is this severity value valid / what does it mean?" — definitional, no corpus.
- "Summarize the matched event fields." — already in the alert payload.
- Trivially benign events where no technique and no suspicious field is present.

Skipping retrieval here honors the course rule of **not moving data that does not need to move**:
less corpus travels to the LLM, less attack surface, lower latency.

## Why RAG over fine-tuning here

The security corpus changes over time and every claim in the report must be attributable to a
source. Fine-tuning would be expensive to refresh on each ATT&CK/playbook update and would not give
addressable citations. Retrieval at inference time satisfies both and keeps the model frozen.
