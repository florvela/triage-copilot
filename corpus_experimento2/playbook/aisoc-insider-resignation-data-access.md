---
documento: Insider: Resignation + Sensitive Access
fuente: playbook
tecnicas: T1530
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/insider-risk/insider-resignation-data-access.playbook.json
licencia: MIT
---

# Insider: Resignation + Sensitive Access

Triggered when a user with a recent resignation flag accesses sensitive data. Read-only mode and HR audit.

## Trigger

Severity: medium, high. Tags: insider-risk.

## Steps

1. Enrich HR resignation status (action: enrich)
2. Force read-only on sensitive scopes (action: http)
3. Investigate exit-risk pattern (action: investigate)
4. Notify HR + manager (action: notify). Message: Resigning user {{alert.user}} accessed sensitive data. Read-only enforced.
5. Open exit-risk ticket (action: create_ticket)
