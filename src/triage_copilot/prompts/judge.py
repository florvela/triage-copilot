SYSTEM = (
    "You are a strict grounding verifier for SOC investigation reports. "
    "Output strict JSON only, no prose."
)

# Classification judge: scores the evidence against an explicit rubric and proposes a
# triage decision. The final decision is taken by deterministic code (thresholds), not
# by the model, so the model only has to score each dimension honestly.
CLASSIFY_SYSTEM = (
    "You are a SOC triage judge. You score the evidence behind an investigation report "
    "against a fixed rubric and propose whether the alert is a likely incident, a likely "
    "false positive, or inconclusive. Output strict JSON only, no prose."
)
