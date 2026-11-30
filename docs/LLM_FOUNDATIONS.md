# LLM foundations, applied to this copilot

A short, applied pass over the class-1 refresher — tokenizers, the context window, and
in-context learning — mapped to where each one actually shows up in `secops-rag-copilot`.
The project lives entirely in the **inference** branch (a frozen local model, llama3.1 via
Ollama); none of this involves training, so the levers are the prompt, the context, and how
much of each we spend.

## 1. Tokenizers and length control

A tokenizer splits text into sub-word units before the model sees it. The families from
class — WordPiece (BERT), BPE (GPT), SentencePiece (llama/T5) — all exist to keep a bounded
vocabulary while still covering rare strings (an IP, a MITRE id like `T1078.004`, a hash) by
breaking them into pieces. Two consequences matter here:

- **Exact technical tokens are fragile for the dense branch.** An id such as `T1078.004`
  gets fragmented by the embedding model's tokenizer, so semantic similarity alone matches it
  poorly. That is precisely why retrieval is **hybrid**: the sparse BM25 branch
  (`rag/bm25_index.py`) matches the exact token, while the dense branch (`rag/dense_index.py`)
  matches the surrounding meaning. See `docs/RETRIEVAL.md`.
- **Tokens are the unit of cost and of the budget.** We never need the model's exact
  tokenizer to enforce a budget locally, so `investigation/compression.py` uses a cheap
  estimate (`approx_tokens`, ~4 chars/token) to bound how much evidence is packed into the
  prompt. Latency and call counts are metered per run in `llm/metering.py`.

## 2. The context window

The context window is the hard cap on prompt + retrieved context + generated output. llama3.1
local has a limited window, so the pipeline is built to stay well inside it rather than to
fill it:

- **Retrieve wide, keep narrow.** `top_retrieve` pulls a broad candidate set, the
  cross-encoder re-ranks, and only `top_final` (5) chunks of ≤ `max_tokens` (200) each reach
  the prompt — on the order of ~1k tokens of evidence (`config/config.json`).
- **De-dup and compress before the handoff.** `investigation/compression.py` keeps the
  highest-scoring chunk per document and trims to a token budget, so a single verbose document
  cannot crowd out the window (`per_doc_cap` enforces the same at rank time).
- **Budget guardrails.** `investigation/budget.py` caps LLM calls and wall-clock time, so the
  iterative replanning loop cannot run the context/calls away. Because the evidence packed is
  small, the optional context-summary step (CLASE1-T17) is deliberately **not** wired in — it
  would never trigger at this scale.

Query transformation (`rag/query_transform.py`, CLASE1-T16) interacts with the window on the
*input* side: HyDE and decomposition widen retrieval without enlarging the final prompt,
because the transformed queries only affect which chunks are fetched, not how many are kept.

## 3. In-context learning (ICL)

The frozen model is steered entirely in the prompt — zero/few-shot instruction, output-format
contracts, and structured reasoning — never by fine-tuning. Strategy per agent:

| Agent | Prompt | ICL strategy |
| --- | --- | --- |
| Planner | `prompts/planner.py` | Zero-shot instruction + **strict JSON contract** (decompose the alert into subquestions / remediation queries). Decomposition is itself a query-transformation technique. |
| Investigator | — (no LLM prompt) | Retrieval agent; reasons via the ReAct trace (`investigation/models.py: ReActStep`), not a generative prompt. |
| Judge (grounding) | `prompts/judge.py: SYSTEM` | Zero-shot verifier with a JSON contract; the final decision is taken by deterministic thresholds, not the model. |
| Judge (classify) | `prompts/judge.py: CLASSIFY_SYSTEM` | **Rubric-scored** zero-shot: the model scores fixed criteria, code applies the abstention policy. |
| Report | `prompts/report.py: REPORT_SYSTEM` | Instruction + **hedging discipline** (state as fact only what evidence supports; mark inference as a hypothesis) + mandatory `[source]` citation + fenced-data injection defence. |
| Remediator | `prompts/remediator.py` | Instruction + tool/function-calling contract over the MCP tools. |
| Closure | `prompts/report.py: CLOSURE_SYSTEM` | Zero-shot summarisation constrained to the report + action list. |

Two patterns recur and are worth naming:

- **Output-format contracts as ICL.** Every agent that must be parsed is told to emit *strict
  JSON only*; `llm/client.py: _extract_json` plus a one-shot retry in `agents/planner.py`
  absorb the small-model noise. The format instruction is doing the same job a few-shot example
  would, more cheaply.
- **Chain-of-thought stays implicit.** The local reasoning model is not asked to dump its
  scratchpad into the window; instead the *agent loop* is the explicit reasoning trace
  (plan → retrieve → judge → remediate), captured as `ReActStep`s so the run is auditable
  without spending tokens on verbose CoT.

## 4. Why inference, not fine-tuning

The security corpus (MITRE ATT&CK, playbooks, runbooks, incidents) changes over time, so the
knowledge lives in the retrievable corpus and the model stays frozen — the RAG-vs-fine-tuning
call is argued in `docs/RAG_VS_FINETUNING.md`. The foundations above are therefore the entire
control surface: tokenizer-aware hybrid retrieval, a disciplined context budget, and ICL by
prompt contract.
