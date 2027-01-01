---
documento: BEC: Impersonation Domain Quarantine
fuente: playbook
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/bec/bec-impersonation-domain.playbook.json
licencia: MIT
---

# BEC: Impersonation Domain Quarantine

Triggered when an inbound email originates from a domain that look-alikes an executive or vendor. Quarantines and blocks.

## Trigger

Severity: high. Tags: bec.

## Steps

1. Enrich sender domain (action: enrich)
2. Quarantine impersonation message (action: http)
3. Block sender domain (action: http)
4. Investigate BEC campaign (action: investigate)
5. Notify SOC (action: notify). Message: Impersonation domain {{alert.sender_domain}} blocked.
6. Open BEC ticket (action: create_ticket)
