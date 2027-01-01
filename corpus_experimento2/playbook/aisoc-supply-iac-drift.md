---
documento: Supply Chain: IaC Drift Detected
fuente: playbook
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/supply-chain/supply-iac-drift.playbook.json
licencia: MIT
---

# Supply Chain: IaC Drift Detected

Triggered when production infra deviates from IaC source of truth in a security-relevant way. Reverts to declared state.

## Trigger

Severity: medium, high. Tags: supply-chain.

## Steps

1. Revert to declared IaC state (action: http)
2. Investigate drift cause (action: investigate)
3. Notify platform team (action: notify). Message: IaC drift {{alert.resource_id}} reverted.
4. Open IaC-drift ticket (action: create_ticket)
