---
documento: Cloud: Unexpected Cross-Account Trust
fuente: playbook
tecnicas: T1078.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-cross-account-trust.playbook.json
licencia: MIT
---

# Cloud: Unexpected Cross-Account Trust

Triggered when a role trust policy adds an external account ID not on the allow-list. Revokes and audits.

## Trigger

Severity: critical. Tags: cloud-misconfig.

## Steps

1. Remove cross-account trust (action: http)
2. Audit assumptions in dark window (action: investigate)
3. Page cloud-sec (action: notify). Message: Cross-account trust to {{alert.external_account}} removed from {{alert.role}}.
4. Open cross-account ticket (action: create_ticket)
