---
documento: Suspicious Sign-In: Anomalous Authentication Response
fuente: playbook
tecnicas: T1078, T1110, T1556
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/suspicious-signin/suspicious-signin-response.playbook.json
licencia: MIT
---

# Suspicious Sign-In: Anomalous Authentication Response

Triggered by identity provider or SIEM alert for a suspicious sign-in event (impossible travel, new device, unknown location, off-hours, anomalous behavior score). Verifies legitimacy, enforces MFA step-up, and disables if confirmed malicious.

## Trigger

Severity: medium, high, critical. Tags: suspicious-signin, anomalous-login, impossible-travel, new-device.

## Inputs

- user: User account that performed the suspicious sign-in
- source_ip: Source IP of the suspicious login
- user_agent: Browser/device user-agent string
- country: Country where the login originated
- risk_score: Risk score from IdP (0-100)

## Steps

1. Enrich source IP geo and threat intel (action: enrich)
2. Search SIEM for recent sign-in history for this user (action: search_siem)
3. Force step-up MFA challenge for user (action: force_mfa)
4. Revoke current active sessions (force re-auth) (action: revoke_session)
   Condition: inputs.risk_score >= 70 or inputs.country == 'high_risk'
5. Approval gate — disable user account (if confirmed compromise) (action: approval). Message: Disable account for '{{inputs.user}}'? Sign-in from {{inputs.country}} (IP: {{inputs.source_ip}}, risk: {{inputs.risk_score}}). Only if confirmed malicious.
   On failure: abort
6. Disable user account in IdP (action: disable_user)
   Condition: steps.approval_disable_user.outcome == 'approved'
   On failure: abort
7. Block source IP if confirmed malicious (action: block_ip)
   Condition: steps.approval_disable_user.outcome == 'approved' && inputs.source_ip != null
8. Suspicious sign-in investigation (action: investigate)
9. Notify identity security team (action: notify). Message: Suspicious sign-in for {{inputs.user}} from {{inputs.country}} (IP: {{inputs.source_ip}}, risk: {{inputs.risk_score}}). MFA forced: {{context.mfa_success}}. Sessions revoked: {{context.revoke_success}}.
10. Open suspicious sign-in ticket (action: create_ticket)
