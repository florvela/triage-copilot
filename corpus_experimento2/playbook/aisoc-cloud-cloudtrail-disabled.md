---
documento: Cloud: CloudTrail Disabled — Re-enable
fuente: playbook
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-cloudtrail-disabled.playbook.json
licencia: MIT
---

# Cloud: CloudTrail Disabled — Re-enable

Triggered when a CloudTrail trail is stopped. Restarts trail and audits API calls in the dark window.

## Trigger

Severity: critical. Tags: cloud-misconfig.

## Steps

1. Re-enable CloudTrail (action: http)
2. Audit dark-window calls (action: investigate)
3. Page cloud-sec (action: notify). Message: CloudTrail {{alert.trail}} restarted.
4. Open CloudTrail ticket (action: create_ticket)
