**Investigation Report: Suspicious Console Sign-in Activity**

**Technique:** T1110.001 - Brute Force

**Summary:** This report analyzes a suspicious console sign-in activity detected by the security monitoring system. The alert indicates multiple failed console sign-ins against a single identity followed by a successful sign-in from the same source IP.

**Analysis:**

The alert is consistent with a known tactic, technique, and procedure (TTP) used by attackers, as described in the Playbook: Brute Force / Password Guessing Response [Playbook — Brute Force / Password Guessing Response (p.1 1.4)]. This TTP involves repeated authentication failures against a single identity followed by a success.

The evidence supports the fact that there were multiple failed console sign-ins followed by a successful sign-in from the same source IP [MATCHED_EVENT]. This pattern is indicative of a brute force attack, which may indicate a compromised identity or a weak password [Incident Report — 2024-11 Brute Force Against IAM User — Summary (p.1 final)].

**Recommended Response:**

Based on the evidence and the Playbook: Brute Force / Password Guessing Response [Playbook — Brute Force / Password Guessing Response (p.1 1.4)], we recommend the following steps:

1. Disable the identity's console password to stop interactive access [Runbook — Rotate Compromised Cloud Credentials — Steps (p.2 3.0)].
2. Review recent credential-creation events (`CreateAccessKey`, `UpdateLoginProfile`) to detect persistence set up during the intrusion [Runbook — Rotate Compromised Cloud Credentials — Steps (p.2 3.0)].

**Conclusion:**

The suspicious console sign-in activity detected by the security monitoring system is consistent with a known TTP used by attackers. The recommended response is to disable the identity's console password and review recent credential-creation events to detect potential persistence.

## Evidence gaps / next steps

The evidence was insufficient to classify this alert (inconclusive). Missing or weak:

- More information on the source IP and its connection to the attacker
- Corroboration from other security tools or systems
- report not grounded after 1 corrective attempt(s): The report states 'This pattern is indicative of a brute force attack, which may indicate a compromised identity or a weak password' which is a hedged hypothesis and acceptable. However, the plain statement 'the account is compromised' is not supported by the evidence and should be listed as unsupported. | unsupported: the account is compromised; the deletion was performed by an attacker

Recommended next steps: collect the evidence above, re-run the investigation, and escalate to a human analyst if it remains inconclusive.