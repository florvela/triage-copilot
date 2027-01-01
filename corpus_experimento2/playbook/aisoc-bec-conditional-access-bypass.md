---
documento: BEC: Conditional Access Policy Bypass
fuente: playbook
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/bec/bec-conditional-access-bypass.playbook.json
licencia: MIT
---

# BEC: Conditional Access Policy Bypass

Triggered when a BEC-related sign-in succeeds from a region that should be blocked by Conditional Access. Restores policy.

## Trigger

Severity: high, critical. Tags: bec.

## Steps

1. Enrich CA policy state (action: enrich)
2. Restore conditional access policy (action: http)
3. Investigate CA bypass (action: investigate)
4. Page identity team (action: notify). Message: CA policy {{alert.policy_id}} re-enabled. Bypass observed.
5. Open CA-bypass ticket (action: create_ticket)
