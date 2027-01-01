---
documento: Cloud: Security Group Opens 0.0.0.0/0
fuente: playbook
tecnicas: T1190
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-security-group-open.playbook.json
licencia: MIT
---

# Cloud: Security Group Opens 0.0.0.0/0

Triggered when a security group rule allows ingress from 0.0.0.0/0 to a sensitive port. Closes the rule and audits the change.

## Trigger

Severity: high, critical. Tags: cloud-misconfig.

## Steps

1. Remove 0.0.0.0/0 ingress rule (action: http)
2. Audit who made the change (action: investigate)
3. Notify cloud team (action: notify). Message: SG {{alert.sg}} 0.0.0.0/0 ingress removed.
4. Open SG ticket (action: create_ticket)
