---
documento: Brute Force: Account Lockout and Source Block
fuente: playbook
tecnicas: T1110, T1110.001, T1110.003
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/brute-force/brute-force-lockout.playbook.json
licencia: MIT
---

# Brute Force: Account Lockout and Source Block

Triggered by detection of repeated failed authentication attempts (password spray, credential stuffing, RDP/SSH brute force). Locks out the targeted account, blocks the source IP, and triggers investigation.

## Trigger

Severity: medium, high, critical. Tags: brute-force, password-spray, credential-stuffing, rdp-brute, ssh-brute.

## Inputs

- user: Targeted user account (may be null for password spray targeting many users)
- source_ip: Attacking source IP or range
- failure_count: Number of failed authentication attempts that triggered this alert
- target_service: Service being brute-forced (ssh, rdp, web, vpn, idp)
- attack_type: Type of brute-force attack (password-spray, credential-stuffing, dictionary)

## Steps

1. Enrich source IP (threat intel, reputation, ASN) (action: enrich)
2. Search SIEM for prior activity from attacking IP (action: search_siem)
3. Block attacking source IP at perimeter (action: block_ip)
4. Approval gate — temporarily disable targeted account (action: approval). Message: Temporarily disable account '{{inputs.user}}' due to brute-force attack ({{inputs.failure_count}} failures from {{inputs.source_ip}})?
   Condition: inputs.user != null
   On failure: abort
5. Temporarily disable targeted user account (action: disable_user)
   Condition: steps.approval_disable_account.outcome == 'approved' && inputs.user != null
6. Revoke active sessions for targeted user (action: revoke_session)
   Condition: steps.approval_disable_account.outcome == 'approved' && inputs.user != null
7. Create SIEM notable event for brute force campaign (action: create_notable_event)
8. Brute force investigation (action: investigate)
9. Notify SOC and identity team (action: notify). Message: Brute force alert: {{inputs.attack_type}} from {{inputs.source_ip}} against {{inputs.target_service}} ({{inputs.failure_count}} failures). IP blocked: {{context.block_success}}. User disabled: {{context.disable_success}}.
10. Open brute force ticket (action: create_ticket)
