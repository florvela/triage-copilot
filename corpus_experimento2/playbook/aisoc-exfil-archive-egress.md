---
documento: Exfil: Archive File Egress (.zip / .7z / .rar)
fuente: playbook
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/data-exfil/exfil-archive-egress.playbook.json
licencia: MIT
---

# Exfil: Archive File Egress (.zip / .7z / .rar)

Triggered when a host uploads an archive to an external dest. Holds the file in DLP review queue and notifies user's manager.

## Trigger

Severity: medium, high. Tags: data-exfil.

## Steps

1. Enrich destination (action: enrich)
2. Send to DLP review queue (action: http)
3. Investigate archive content (action: investigate)
4. Notify user's manager (action: notify). Message: Archive upload by {{alert.user}} to {{alert.dst_host}} queued for DLP review.
5. Open DLP ticket (action: create_ticket)
