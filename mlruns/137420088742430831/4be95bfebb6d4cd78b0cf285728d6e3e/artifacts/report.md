**Investigation Report**

**Technique:** T1110.001 - Brute Force (MITRE)

**Summary:**

The alert detected a pattern of multiple failed console sign-ins against a single identity (svc.deploy) followed by a successful sign-in from the same source IP (198.51.100.20). This pattern is consistent with the definition of Brute Force (T1110.001) [Playbook — Brute Force / Password Guessing Response (p.1 1.4)].

**Analysis:**

Upon reviewing the evidence, it appears that the account 'svc.deploy' experienced a series of failed console sign-ins, which may indicate a potential security issue [Incident Report — 2024-11 Brute Force Against IAM User — Summary (p.1 final)]. However, the evidence does not support the claim that the account is compromised. The successful sign-in from the same source IP may be a legitimate action, or it may be a sign of an attacker attempting to cover their tracks.

**Recommended Response:**

Based on the evidence, it is worth reviewing the account 'svc.deploy' for potential security issues and considering rotating its compromised cloud credentials [Runbook — Rotate Compromised Cloud Credentials (p.1 3.0)]. Additionally, it may be beneficial to audit the activity of the attacker to determine the extent of the compromise [Cloud Account Takeover Response (p.1 1.0)].

**Conclusion:**

The detected pattern of failed console sign-ins followed by a successful sign-in is consistent with the definition of Brute Force (T1110.001). However, the evidence does not support the claim that the account is compromised. Further investigation is required to determine the root cause of the issue and to take appropriate action to secure the account.

## Evidence gaps / next steps

The evidence was insufficient to classify this alert (inconclusive). Missing or weak:

- More information about the source IP (198.51.100.20) and its reputation
- Corroboration that the successful sign-in was not a legitimate action
- Further analysis of the account 'svc.deploy' to determine the root cause of the issue
- report not grounded after 3 corrective attempt(s): The evidence does not support the claim that the account is compromised. The successful sign-in from the same source IP may be a legitimate action, or it may be a sign of an attacker attempting to cover their tracks. | unsupported: The account is compromised

Recommended next steps: collect the evidence above, re-run the investigation, and escalate to a human analyst if it remains inconclusive.