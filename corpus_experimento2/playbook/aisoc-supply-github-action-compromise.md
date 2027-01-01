---
documento: Supply Chain: GitHub Action Compromise
fuente: playbook
tecnicas: T1195.002
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/supply-chain/supply-github-action-compromise.playbook.json
licencia: MIT
---

# Supply Chain: GitHub Action Compromise

Triggered when a referenced GitHub Action SHA changes unexpectedly or matches a compromise advisory. Pin to last-known-good and audit.

## Trigger

Severity: high, critical. Tags: supply-chain.

## Steps

1. Pin Action to last-known-good SHA (action: http)
2. List workflows using this Action (action: http)
3. Investigate Action compromise (action: investigate)
4. Page eng-sec (action: notify). Message: GH Action {{alert.action}} pinned to {{alert.lkg_sha}}.
5. Open Action-compromise ticket (action: create_ticket)
