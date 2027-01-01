---
documento: Ransomware: File-Server Encryption Activity
fuente: playbook
tecnicas: T1486
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ransomware/ransomware-fileserver-encrypt.playbook.json
licencia: MIT
---

# Ransomware: File-Server Encryption Activity

Triggered by mass-rename / mass-extension-change on a file server. Network-segments the host to halt SMB lateral encryption.

## Trigger

Severity: critical. Tags: ransomware.

## Steps

1. Network-segment file server (action: isolate_host)
   On failure: abort
2. Push deny rule to firewall (SMB) (action: http)
3. Forensic investigation (action: investigate)
4. Page storage and on-call (action: notify). Message: File-server ransomware: {{alert.host}}. SMB egress blocked.
5. Open SEV1 ticket (action: create_ticket)
