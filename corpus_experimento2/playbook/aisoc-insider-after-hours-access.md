---
documento: Insider: Anomalous After-Hours Access
fuente: playbook
tecnicas: T1078
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/insider-risk/insider-after-hours-access.playbook.json
licencia: MIT
---

# Insider: Anomalous After-Hours Access

Triggered when a user accesses sensitive systems outside their normal pattern. Step-up MFA and log for HR review.

## Trigger

Severity: medium. Tags: insider-risk.

## Steps

1. Enrich user normal pattern (action: enrich)
2. Force MFA step-up (action: http)
3. Score anomaly likelihood (action: investigate)
4. Open after-hours review (action: create_ticket)
