# ADR 0001 — Deployment: local/on-premise vs cloud

- Status: Accepted
- Context: SOC alert triage copilot (multi-agent + hybrid RAG) processing SIEM alerts.

## Context

The copilot ingests structured SIEM alerts and investigates them over a security corpus
(MITRE ATT&CK, playbooks, runbooks, incidents) with a multi-agent pipeline backed by an
LLM. We must decide where the inference and data layers run: self-hosted/on-premise
(today: Ollama + a local model) versus a managed cloud service (e.g. Amazon Bedrock,
SageMaker, or an LLM API behind EC2/EKS). The decision is evaluated on the four factors
from the course: security, availability, personalization, and cost.

## Decision

Run the copilot **local/self-hosted** by default, keeping cloud as a documented
fallback for scale.

## Rationale (four factors)

| Factor | Local / on-premise (chosen) | Cloud (managed) |
| --- | --- | --- |
| Security | Alerts carry sensitive SIEM data (hosts, identities, IPs). Self-hosting keeps that data inside the trust boundary; nothing leaves for a third-party endpoint, lowering exposure and easing regulatory/data-residency constraints. | Data crosses to a provider; needs DPAs, private networking, and trust in the provider's retention/guardrails. |
| Availability | No external dependency or per-request quota; latency is bounded by local hardware. Must provision and operate that hardware (GPU/CPU). | High uptime and elastic throughput out of the box; subject to provider limits, outages, and network latency. |
| Personalization | Full control of the **inference server**: decoding parameters (temperature, sampling), KV-cache, batching, quantized models, and prompt caching — tuned per task (see model tiering, CLASE4-T01). | Closed providers expose few inference knobs; customization is limited to the parameters they surface. |
| Cost | No per-token API cost; the spend is fixed hardware + operations. Good fit for the project's "local and free" goal. | Low upfront cost, fast to iterate, but per-token/operational cost grows with volume. |

## Inference-server parameters controlled locally (and not by a closed provider)

Self-hosting the inference server (Ollama, and optionally vLLM/TGI) gives direct control
over: decoding strategy and sampling parameters, KV-cache reuse, request batching,
speculative decoding, context length, and explicit prompt/response caching (CLASE4-T03).
A closed managed API typically exposes only a small subset of these.

## Cloud alternative and when to reconsider

Adopt a cloud/hybrid deployment if any of the following holds:

- Sustained throughput exceeds what local hardware can serve (many concurrent analysts).
- A larger or fine-tuned model is required and cannot run on available local hardware.
- High-availability/DR guarantees are needed beyond a single-site deployment.

In that case, an AI gateway (LiteLLM, CLASE4-T02) keeps the application unchanged by
routing to a cloud backend with fallback, and sensitive fields are minimized/redacted
before they leave the trust boundary.

## Consequences

- We own capacity planning, patching, and model lifecycle for the local stack.
- The LLM port stays provider-agnostic (`build_llm`), so the local→cloud switch is a
  configuration/adapter change, not a rewrite.
