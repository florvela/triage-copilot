---
documento: Ransomware: Host Isolation & Snapshot
fuente: playbook
tecnicas: T1486
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ransomware/ransomware-host-isolate.playbook.json
licencia: MIT
---

# Ransomware: Host Isolation & Snapshot

Immediate host isolation, disk snapshot for forensics, page on-call. Standard first-response for endpoint ransomware.

## Trigger

Severity: critical. Tags: ransomware.

## Steps

1. Isolate host (EDR) (action: isolate_host)
   On failure: abort
2. Snapshot host disk (action: http)
3. Enrich file hash (action: enrich)
4. Forensic investigation (action: investigate)
5. Page on-call (SEV1) (action: notify). Message: RANSOMWARE: {{alert.host}} isolated. Snapshot {{context.snapshot_id}} taken.
6. Open SEV1 ticket (action: create_ticket)
