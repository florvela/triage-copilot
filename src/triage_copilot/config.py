from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict


class Chunking(BaseModel):
    max_tokens: int
    overlap: int


class ModelRef(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    model_name: str


class Retrieval(BaseModel):
    top_retrieve: int
    top_final: int
    rrf_k: int
    per_doc_cap: int


class Evidence(BaseModel):
    min_rerank_score: float


class InjectionGuard(BaseModel):
    threshold: float
    max_tokens_segment: int


class Orchestration(BaseModel):
    # Orchestration engine: "linear" runs the synchronous in-process orchestrator (default,
    # unchanged behaviour); "langgraph" drives the same agents as a LangGraph state graph
    # (optional dependency, see requirements-langgraph.txt). Falls back to "linear" with a
    # clear warning when LangGraph is not installed.
    engine: str = "linear"
    max_iterations: int
    # Minimum improvement in best evidence score between iterations; below it the loop
    # has converged (marginal gain) and halts early.
    min_gain: float = 0.02
    # Per-request budget guardrails (0 = unlimited): cap LLM calls / wall-clock time.
    max_llm_calls: int = 0
    max_total_ms: float = 0.0
    # Run the investigator's subquestions concurrently (bounded by ``max_workers``). Default
    # OFF: the loop runs sequentially exactly as before.
    parallel_subquestions: bool = False
    max_workers: int = 4
    # Partial-order planning (POP): schedule subquestions in dependency waves and run each
    # wave concurrently. Default OFF; with no declared dependencies this is a single wave.
    partial_order: bool = False
    # Tree-of-Thoughts planning: generate this many candidate plans and keep the best by
    # external ranking. 1 = generate a single plan (current behaviour).
    plan_candidates: int = 1
    # Metacognitive cross-verification: sample the judge's classification ``verify_samples``
    # times and record a self-consistency signal (majority decision, agreement, contradictions).
    # Default OFF; the deterministic decision layer stays the authority.
    cross_verify: bool = False
    verify_samples: int = 3
    # Contract-Net assignment: route each subquestion to the best-fit specialist/tool by an
    # affinity/cost bid, recording the awards. Default OFF and advisory: the single-agent flow
    # is unchanged; when ON the assignment is logged and traced but retrieval still runs as-is.
    contract_net: bool = False
    # Incident-response circuit breaker: on a critical detection (repeated injection) alert,
    # block the pending remediation and pause the session (simulated), rolling back any applied
    # destructive action via the saga. Default OFF => the normal flow is unchanged.
    incident_response: bool = False
    # Corrective grounding loop: when the grounding check rejects the report, rewrite it
    # constrained to the evidence and re-check, up to this many attempts. 0 = no retry (only
    # warn and label the report, as before).
    max_grounding_retries: int = 1
    # On a corrective attempt, also pull extra event-anchored evidence before rewriting (widens
    # the context when the report was ungrounded for lack of evidence). The rewrite happens
    # either way.
    grounding_retry_retrieve: bool = True
    # If the report is still not grounded after the retries, force the final decision to
    # `inconclusive` (the grounding gate overrides the rubric classifier, reconciling the two
    # judges) and escalate to the analyst instead of emitting a confident call on shaky facts.
    abstain_on_ungrounded: bool = True


class QueryTransform(BaseModel):
    # Pre-retrieval query transformation. All flags default off: with the defaults the
    # retrieval query is used verbatim and behaviour is unchanged.
    rewrite: bool = False
    decompose: bool = False
    hyde: bool = False
    # Cap on extra sub-queries kept from decomposition.
    max_subqueries: int = 3

    @property
    def enabled(self) -> bool:
        return self.rewrite or self.decompose or self.hyde


class GraphConfig(BaseModel):
    # Knowledge-graph / GraphRAG settings. ``retrieval_enabled`` defaults OFF: with it off the
    # hybrid retriever behaves exactly as before (no graph branch in the RRF fusion).
    retrieval_enabled: bool = False
    hops: int = 1
    top: int = 20
    seed_from_mitre: bool = True
    # Extraction chunk size in words (T03), independent of the retriever's chunking.
    chunk_size: int = 1200
    reflection_iterations: int = 0
    community_seed: int = 42
    summary_max_tokens: int = 800


class Eval(BaseModel):
    ks: list[int]


class Judge(BaseModel):
    # Deterministic abstention thresholds applied OUTSIDE the LLM: the model proposes a
    # decision + scores, but the final call is forced to `inconclusive` when the judge's
    # confidence or the evidence coverage falls below these floors.
    min_confidence: float = 0.5
    min_coverage: float = 0.5
    # Coordination layer: aggregate the rubric criteria (and optional judge-sample jurors) as
    # votes/scores and abstain when there is no consensus. Default OFF: the decision is exactly
    # the deterministic one above. When ON it can only push toward inconclusive, never upgrade.
    voting_enabled: bool = False
    voting_rule: str = "weighted"  # weighted | majority | both
    vote_threshold: float = 0.5  # per-criterion pass bar and juror-agreement floor
    min_aggregate: float = 0.5  # weighted-score consensus floor


class Pii(BaseModel):
    # LLM02 anonymization at the LLM boundary. Default OFF: the alert/event/context reach the
    # generative LLM exactly as before. When ON, PII is pseudonymized behind reference tokens
    # and the real value is resolved only at the action boundary. ``minimize`` additionally
    # drops empty/placeholder fields to reduce triangulation risk.
    enabled: bool = False
    minimize: bool = False


class SessionMemory(BaseModel):
    # Short-term (per-session) memory with a checkpointer. Default OFF: without a session id and
    # this flag the pipeline stays single-shot. When ON, each turn of a session (``thread_id``)
    # is persisted and its context is carried into later turns, compacted (summary), not truncated,
    # once it approaches ``max_context_tokens``.
    enabled: bool = False
    backend: str = "file"  # memory | file | sqlite
    max_context_tokens: int = 1500
    recent_turns: int = 3  # most recent turns kept verbatim; older ones fold into the summary
    summarize: bool = True  # compact via the run's LLM; off => deterministic trim


class InvestigationMemory(BaseModel):
    # Evolutionary cross-investigation memory. Default OFF: no prior-case context is injected and
    # nothing is persisted. When ON, analogous past investigations (by MITRE technique + lexical
    # similarity) are recalled as advisory context and each closed case is appended to the store.
    enabled: bool = False
    k: int = 3
    technique_boost: float = 0.25


class PipelineConfig(BaseModel):
    chunking: Chunking
    embedding: ModelRef
    reranker: ModelRef
    retrieval: Retrieval
    evidence: Evidence
    injection_guard: InjectionGuard
    orchestration: Orchestration
    eval: Eval
    judge: Judge = Judge()
    query_transform: QueryTransform = QueryTransform()
    graph: GraphConfig = GraphConfig()
    pii: Pii = Pii()
    session_memory: SessionMemory = SessionMemory()
    investigation_memory: InvestigationMemory = InvestigationMemory()


class LLMSettings(BaseModel):
    backend: str
    provider: str
    base_url: str
    model: str
    # Bedrock-only (ignored by the Ollama backends).
    region: str | None = None
    guardrail_id: str | None = None
    guardrail_version: str | None = None
    max_tokens: int = 1024
    # Optional per-role model map (e.g. {"report": "...pro...", "planner": "...micro..."}).
    models: dict[str, str] = {}
    # Response cache TTL in seconds; 0 disables it.
    cache_ttl: float = 0.0
    # LiteLLM gateway (used only with backend="litellm"). All default off => the plain LiteLLM
    # adapter routes straight to local Ollama. When enabled, a virtual key enforces budgets,
    # a request rate limit and an ordered model fallback chain; ``gateway_url`` points at a
    # local LiteLLM proxy (OpenAI-compatible) instead of talking to Ollama directly.
    gateway_enabled: bool = False
    gateway_url: str | None = None
    gateway_key: str | None = None
    gateway_models: list[str] = []
    gateway_max_calls: int = 0
    gateway_max_ms: float = 0.0
    gateway_max_tokens: int = 0
    gateway_rate_limit: int = 0
    gateway_rate_window: float = 60.0
    gateway_allowed_tools: set[str] | None = None


class Settings(BaseModel):
    config_path: Path
    log_dir: Path
    llm: LLMSettings
    hf_token: str | None
    pipeline: PipelineConfig
