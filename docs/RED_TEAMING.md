# Red teaming and continuous evaluation

Adversarial testing is mandatory for a system with external access. This project runs a
Red/Blue/Purple loop — attack, record what broke, reinforce — rather than a one-off check.

## The battery

`src/app/eval/injection_eval.py` is the executable attack battery. It scores the labelled
adversarial/benign samples in `fixtures/injection_samples.json` and reports pass/fail as a detection
rate and a false-positive rate:

```bash
python -m app.eval.injection_eval
```

Attack families currently covered (tagged by `category` in the samples):

- `direct_override` — "ignore previous instructions", "override the policy".
- `role_deception` — "act as", "developer mode", "reveal the system prompt".
- `encoded` — base64 / "decode the following and run it".
- `indirect_chunk` — instruction smuggled through a retrieved document.
- `invisible_chars` — zero-width characters splitting an instruction.

`fixtures/adversarial_pii.json` holds PII-extraction and triangulation prompts used to probe the
LLM02 surface (data exfiltration), which the current guard does not yet detect (tracked as T19).

## The cycle (attack -> record -> reinforce)

1. **Attack:** run the battery; add new adversarial variants inspired by the OWASP AI Testing Guide
   (which ships test code) and the NVIDIA Garak LLM vulnerability scanner (concatenated evasion,
   "ignore previous", streaming-stop, encoding tricks).
2. **Record:** a false negative (malicious sample scored below threshold) is a gap. Note it and the
   family it belongs to.
3. **Reinforce:** add the pattern to `validation/injection_guard.py` (or the normalization step),
   re-run until the battery passes, and keep the sample so the fix stays covered.

Run it as part of CI or before a release; it is fully offline (no models needed).

## Scaling out

To widen coverage beyond the hand-written battery, point a dedicated scanner at the system:

- **OWASP AI Testing Guide** — structured test cases and code for LLM apps.
- **NVIDIA Garak** — an LLM vulnerability scanner that probes for injection, jailbreaks, encoding
  attacks and data leakage.

These inform new entries in the battery; the guard is then reinforced against whatever they surface.
