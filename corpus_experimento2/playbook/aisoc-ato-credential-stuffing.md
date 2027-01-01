---
documento: ATO: Credential Stuffing — Block & Reset
fuente: playbook
tecnicas: T1110.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/account-takeover/ato-credential-stuffing.playbook.json
licencia: MIT
---

# ATO: Credential Stuffing — Block & Reset

Triggered by high-volume failed logins from a single source. Blocks the IP range, identifies impacted users, and forces resets.

## Trigger

Severity: high, critical. Tags: account-takeover.

## Steps

1. Enrich source IP reputation (action: enrich)
2. Block source IP (action: block_ip)
   On failure: abort
3. List impacted users (action: http)
4. Investigate cred-stuffing campaign (action: investigate)
5. Force reset for impacted users (action: http)
6. Page identity team (action: notify). Message: Credential stuffing from {{alert.source_ip}}: {{context.impacted_user_count}} users reset.
7. Open ATO ticket (action: create_ticket)
