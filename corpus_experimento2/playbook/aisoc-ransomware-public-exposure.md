---
documento: Ransomware: Internet-Exposed Asset Containment
fuente: playbook
tecnicas: T1486
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ransomware/ransomware-public-exposure.playbook.json
licencia: MIT
---

# Ransomware: Internet-Exposed Asset Containment

Triggered when a host with public exposure shows ransomware indicators. Pulls the asset off the internet immediately.

## Trigger

Severity: critical. Tags: ransomware.

## Steps

1. Detach public IP (action: http)
2. Isolate host (EDR) (action: isolate_host)
   On failure: abort
3. Snapshot host disk (action: http)
4. Forensic investigation (action: investigate)
5. Page on-call (SEV1) (action: notify). Message: Internet-exposed host {{alert.host}} pulled off-net. Ransomware suspected.
6. Open SEV1 ticket (action: create_ticket)
