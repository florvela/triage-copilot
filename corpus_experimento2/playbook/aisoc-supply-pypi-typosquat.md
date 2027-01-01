---
documento: Supply Chain: PyPI Typosquat
fuente: playbook
tecnicas: T1195
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/supply-chain/supply-pypi-typosquat.playbook.json
licencia: MIT
---

# Supply Chain: PyPI Typosquat

Triggered when a typosquat package is observed in CI installs. Pulls install lock to canonical name and audits.

## Trigger

Severity: high. Tags: supply-chain.

## Steps

1. Block typosquat at mirror (action: http)
2. List repos with this dependency (action: http)
3. Investigate typosquat (action: investigate)
4. Notify eng team (action: notify). Message: PyPI typosquat {{alert.package_name}} blocked. {{context.repo_count}} repos affected.
5. Open typosquat ticket (action: create_ticket)
