---
documento: Exfil: Large Outbound Upload
fuente: playbook
tecnicas: T1567
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/data-exfil/exfil-large-upload.playbook.json
licencia: MIT
---

# Exfil: Large Outbound Upload

Triggered when a host uploads >X GB to a non-corporate destination in a short window. Blocks destination and investigates.

## Trigger

Severity: high, critical. Tags: data-exfil.

## Steps

1. Enrich destination (action: enrich)
2. Block destination at proxy (action: http)
3. Investigate exfil pattern (action: investigate)
4. Notify SOC (action: notify). Message: Large upload {{alert.bytes_out}} from {{alert.host}} to {{alert.dst_host}} blocked.
5. Open exfil ticket (action: create_ticket)
