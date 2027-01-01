---
documento: Cloud: Root Account MFA Disabled
fuente: playbook
tecnicas: T1556
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-mfa-disabled-root.playbook.json
licencia: MIT
---

# Cloud: Root Account MFA Disabled

Triggered when root MFA is disabled. Re-enables MFA and pages the cloud-platform owner immediately.

## Trigger

Severity: critical. Tags: cloud-misconfig.

## Steps

1. Re-enable root MFA (action: http)
2. Identify actor and intent (action: investigate)
3. Page platform-owner (action: notify). Message: Root MFA was disabled — re-enabled. Investigate {{alert.actor}}.
4. Open root-MFA ticket (action: create_ticket)
