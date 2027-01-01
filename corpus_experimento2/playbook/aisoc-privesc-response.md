---
documento: Privilege Escalation: Detection & Containment
fuente: playbook
tecnicas: T1068, T1134, T1548
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/privilege-escalation/privesc-response.playbook.json
licencia: MIT
---

# Privilege Escalation: Detection & Containment

Triggered by EDR or SIEM alert for privilege escalation activity (sudo abuse, token impersonation, LSASS dump, UAC bypass, etc.). Collects forensics, disables the account if confirmed malicious, and escalates to Tier-2 for post-exploitation review.

## Trigger

Severity: high, critical. Tags: privilege-escalation, privesc, uac-bypass, token-impersonation.

## Inputs

- host: Endpoint where privilege escalation was detected
- user: User account performing the escalation
- technique: MITRE ATT&CK technique ID (e.g. T1068)
- process_name: Offending process name

## Steps

1. Search SIEM for prior activity by this user on this host (action: search_siem)
2. Run AV / EDR scan on host (action: run_av_scan)
3. Collect forensic evidence via EDR script (action: run_script)
4. Approval gate — disable user account (action: approval). Message: Disable user account '{{inputs.user}}' due to privilege escalation on '{{inputs.host}}'?
   On failure: abort
5. Disable user account in IdP (action: disable_user)
   Condition: steps.approval_disable_user.outcome == 'approved'
   On failure: abort
6. Revoke all active sessions for user (action: revoke_session)
   Condition: steps.approval_disable_user.outcome == 'approved'
7. Privilege escalation investigation (action: investigate)
8. Notify SOC Tier-2 (action: notify). Message: PrivEsc alert: {{inputs.user}} on {{inputs.host}} (technique: {{inputs.technique}}). Account disabled: {{context.disable_success}}.
9. Open privilege escalation ticket (action: create_ticket)
