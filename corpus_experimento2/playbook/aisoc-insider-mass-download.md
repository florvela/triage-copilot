---
documento: Insider: Mass File Download
fuente: playbook
tecnicas: T1530
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/insider-risk/insider-mass-download.playbook.json
licencia: MIT
---

# Insider: Mass File Download

Triggered when a single user downloads >N files from a sensitive store in <T window. Reduces user permissions and notifies manager.

## Trigger

Severity: high. Tags: insider-risk.

## Steps

1. Enrich user role + tenure (action: enrich)
2. Set sensitive-store ACL to read-only (action: http)
3. Investigate access pattern (action: investigate)
4. Notify user's manager (action: notify). Message: High-volume download by {{alert.user}}. Review needed.
5. Open insider-risk ticket (action: create_ticket)
