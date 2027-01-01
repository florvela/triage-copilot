---
documento: Exfil: Personal Cloud Storage Upload
fuente: playbook
tecnicas: T1567.002
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/data-exfil/exfil-personal-cloud.playbook.json
licencia: MIT
---

# Exfil: Personal Cloud Storage Upload

Triggered when corporate data uploads to a personal cloud (personal Drive, Dropbox, iCloud). Blocks dest, manager notify.

## Trigger

Severity: medium, high. Tags: data-exfil.

## Steps

1. Block destination at proxy (action: http)
2. Investigate access pattern (action: investigate)
3. Notify user's manager (action: notify). Message: Personal-cloud upload by {{alert.user}} to {{alert.dst_host}} blocked.
4. Open exfil ticket (action: create_ticket)
