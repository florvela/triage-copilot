---
documento: Cloud: RDS Instance Publicly Accessible
fuente: playbook
tecnicas: T1190
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-rds-public.playbook.json
licencia: MIT
---

# Cloud: RDS Instance Publicly Accessible

Triggered when an RDS instance toggles to publicly accessible. Removes public access and audits.

## Trigger

Severity: high, critical. Tags: cloud-misconfig.

## Steps

1. Disable RDS public access (action: http)
2. Audit RDS access window (action: investigate)
3. Notify cloud team (action: notify). Message: RDS {{alert.instance}} no longer public.
4. Open RDS-public ticket (action: create_ticket)
