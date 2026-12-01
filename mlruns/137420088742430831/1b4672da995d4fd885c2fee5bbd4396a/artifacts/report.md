**Investigation Report: Suspicious Console Sign-in Activity**

**Summary:**

This report investigates a suspicious pattern of console sign-in activity detected by the alert system. The alert indicates a high severity event, mapping to MITRE technique T1110.001, which describes repeated authentication failures against a single identity followed by a success.

**Analysis:**

The alert indicates that a single IAM user received hundreds of failed console sign-in attempts from one source IP (198.51.100.20) over a short period, followed by a successful sign-in from the same IP. This pattern is consistent with the definition of T1110.001 [Playbook — Brute Force / Password Guessing Response — Playbook: Brute Force / Password Guessing Response (p.1 1.4)].

The evidence suggests that this activity may be suspicious, as it matches a known pattern of brute-force attacks [Incident Report — 2024-11 Brute Force Against IAM User — Summary (p.1 final)]. However, it is essential to note that the evidence does not confirm account compromise, only a suspicious pattern of console sign-in activity.

**Recommended Response:**

Based on the evidence, it is recommended to investigate this incident further and take the following steps:

1. Review the IAM user's account activity to determine if any other suspicious activity has occurred.
2. Check if the source IP (198.51.100.20) belongs to anonymizing infrastructure or a known-bad list.
3. Consider revoking the IAM user's sessions and disabling any compromised credentials.

**Conclusion:**

This event is suspicious due to the pattern of repeated authentication failures followed by a success, which matches a known pattern of brute-force attacks. However, it is essential to note that the evidence does not confirm account compromise. Further investigation is required to determine the full extent of the incident.

**Sources:**

[Incident Report — 2024-11 Brute Force Against IAM User — Summary (p.1 final)]
[Playbook — Brute Force / Password Guessing Response — Playbook: Brute Force / Password Guessing Response (p.1 1.4)]
[Playbook — Cloud Account Takeover Response — Cloud Account Takeover Response (p.1 1.0)]

## Evidence gaps / next steps

The evidence was insufficient to classify this alert (inconclusive). Missing or weak:

- More information about the IAM user's account activity to determine if any other suspicious activity has occurred.
- Corroboration that the source IP (198.51.100.20) belongs to anonymizing infrastructure or a known-bad list.
- report not grounded after 3 corrective attempt(s): The report states that the evidence does not confirm account compromise, only a suspicious pattern of console sign-in activity. | unsupported: the account is compromised

Recommended next steps: collect the evidence above, re-run the investigation, and escalate to a human analyst if it remains inconclusive.