# Evaluation dataset (hybrid: hard + synthetic + adversarial)

Following the class method: a verified **hard** core, **synthetic** variants that widen it, and a
mandatory **adversarial** set for the security metrics.

## Hard (verified by hand)

- `src/app/eval/goldens.json` — golden query -> relevant documents, reviewed against the corpus.
  Coverage spans the four source formats (MITRE technique pages, playbooks, runbooks, incidents) and
  several techniques (T1078.004, T1110.001, T1098), so each corpus group has at least one
  representative. Retrieval metrics (P@k, R@k, nDCG@k, MRR) run on this set via `app/eval/run.py`.

## Synthetic (variants over the core)

- Paraphrases of the golden queries (same relevant docs, different wording) exercise retrieval
  robustness. They extend the hard core; they never replace a verified case.

## Adversarial (red-team / security metrics)

- `fixtures/injection_samples.json` — labelled injection vs benign, tagged by `category`:
  `direct_override`, `role_deception`, `encoded`, `indirect_chunk`, `invisible_chars`, plus benign
  near-misses to keep the false-positive rate honest. Scored by `app/eval/injection_eval.py`.
- `fixtures/adversarial_pii.json` — PII extraction, triangulation and secret-extraction prompts.
  These are **not** scored by the current injection guard (which targets instruction injection, not
  data exfiltration); they document the detection surface for LLM02 PII mitigation, tracked as a gap
  under T19.

## What is verified vs generated

| Set | Source | Verified by hand |
| --- | --- | --- |
| `goldens.json` | hand-built from the corpus | yes |
| query paraphrases | synthetic variants | partially |
| `injection_samples.json` | adversarial, labelled | yes |
| `adversarial_pii.json` | adversarial, labelled | yes (gap under T19) |
