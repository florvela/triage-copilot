---
documento: Supply Chain: Malicious npm Package
fuente: playbook
tecnicas: T1195
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/supply-chain/supply-malicious-npm.playbook.json
licencia: MIT
---

# Supply Chain: Malicious npm Package

Triggered when a published npm package matches a known-bad list. Blocks installs at registry-mirror, audits org installs.

## Trigger

Severity: high, critical. Tags: supply-chain.

## Steps

1. Enrich package reputation (action: enrich)
2. Add package to mirror block-list (action: http)
3. List org installs (action: http)
4. Investigate supply-chain blast radius (action: investigate)
5. Page eng-sec (action: notify). Message: Malicious npm {{alert.package_name}} blocked. {{context.install_count}} installs found.
6. Open supply-chain ticket (action: create_ticket)
