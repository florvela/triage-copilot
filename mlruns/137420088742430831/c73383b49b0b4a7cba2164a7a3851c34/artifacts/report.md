**Investigation Report: Suspicious Console Sign-in Activity**

**Technique:** T1110.001 - Brute Force (MITRE)

**Summary:**

This report investigates a suspicious console sign-in activity detected by the security system. The alert indicates a high severity event, with multiple failed console sign-ins against a single identity followed by a successful sign-in.

**Analysis:**

The evidence shows a burst of failed console sign-in attempts against one identity from a single source IP (198.51.100.20) [Incident Report — 2024-11 Brute Force Against IAM User — Timeline (p.2 final)]. This pattern is consistent with a brute force attack, which is a known tactic used by attackers to gain unauthorized access to cloud resources [Playbook — Brute Force / Password Guessing Response (p.1 1.4)].

The successful sign-in from the same source IP after the failed attempts is also suspicious, as it may indicate that the attacker was able to gain access to the account [Incident Report — 2024-11 Brute Force Against IAM User — Timeline (p.2 final)].

**Suspicious Activity:**

The following fields in the alert are suspicious:

* Multiple failed console sign-ins against a single identity
* Successful sign-in from the same source IP after failed attempts
* Source IP (198.51.100.20) is not identified as a trusted IP

**Recommended Response:**

Based on the evidence, it is recommended to:

* Review the account activity to determine if any other suspicious activity has occurred
* Rotate the compromised cloud credentials to prevent further unauthorized access [Runbook — Rotate Compromised Cloud Credentials (p.1 3.0)]
* Monitor the account for any future suspicious activity

**Note:**

The evidence does not confirm that the account is compromised or that the deletion was performed by an attacker. These claims are unsupported by the evidence and should not be made.

## Evidence gaps / next steps

The evidence was insufficient to classify this alert (inconclusive). Missing or weak:

- More information about the source IP (198.51.100.20) and its reputation
- Confirmation of the account's compromise status
- Corroboration of the successful sign-in's legitimacy
- report not grounded after 1 corrective attempt(s): The evidence does not confirm these claims, and they are not supported by the provided data. | unsupported: The account is compromised; The deletion was performed by an attacker

Recommended next steps: collect the evidence above, re-run the investigation, and escalate to a human analyst if it remains inconclusive.