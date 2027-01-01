---
documento: Cloud: Cloud Access Key Leaked
fuente: playbook
tecnicas: T1552.001
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-key-leak.playbook.json
licencia: MIT
---

# Cloud: Cloud Access Key Leaked

Triggered when a long-lived access key is found in a public repo or paste site. Rotates the key and scans for downstream use.

## Trigger

Severity: critical. Tags: cloud-misconfig.

## Steps

1. Disable leaked key (action: http)
2. Rotate access key (action: http)
3. Find downstream use of key (action: investigate)
4. Page cloud-sec (action: notify). Message: Leaked key {{alert.key_id}} disabled and rotated.
5. Open key-leak ticket (action: create_ticket)
