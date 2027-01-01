---
documento: DDoS: SYN Flood
fuente: playbook
tecnicas: T1498
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ddos/ddos-syn-flood.playbook.json
licencia: MIT
---

# DDoS: SYN Flood

Triggered by SYN flood pattern at edge. Enables SYN cookies and increases backend capacity.

## Trigger

Severity: high, critical. Tags: ddos.

## Steps

1. Enable SYN cookies at edge (action: http)
2. Scale backend capacity (action: http)
3. Investigate flood (action: investigate)
4. Notify network on-call (action: notify). Message: SYN flood on {{alert.target}}. SYN cookies + scale-out.
5. Open SYN-flood ticket (action: create_ticket)
