---
documento: Exfil: Sensitive Data to Removable Media
fuente: playbook
tecnicas: T1052
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/data-exfil/exfil-removable-media.playbook.json
licencia: MIT
---

# Exfil: Sensitive Data to Removable Media

Triggered when a sensitive file is written to a USB volume. Blocks USB writes via EDR policy and opens a ticket.

## Trigger

Severity: medium. Tags: data-exfil.

## Steps

1. Push USB write-block to host (action: http)
2. Investigate file sensitivity (action: investigate)
3. Notify user's manager (action: notify). Message: Sensitive write to USB by {{alert.user}}. Host USB now read-only.
4. Open USB-exfil ticket (action: create_ticket)
