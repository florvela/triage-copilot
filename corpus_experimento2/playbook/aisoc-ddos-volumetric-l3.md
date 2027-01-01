---
documento: DDoS: Volumetric L3/L4
fuente: playbook
tecnicas: T1498
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ddos/ddos-volumetric-l3.playbook.json
licencia: MIT
---

# DDoS: Volumetric L3/L4

Triggered by volumetric flood detection at edge. Engages scrubbing provider and pages on-call.

## Trigger

Severity: critical. Tags: ddos.

## Steps

1. Engage DDoS scrubbing (action: http)
2. Investigate attack signature (action: investigate)
3. Page network on-call (action: notify). Message: L3/L4 DDoS on {{alert.target}}. Scrubbing engaged.
4. Open DDoS ticket (action: create_ticket)
