---
documento: Lateral: Cross-Domain Movement
fuente: playbook
tecnicas: T1021
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/lateral-movement/lateral-cross-domain.playbook.json
licencia: MIT
---

# Lateral: Cross-Domain Movement

Triggered when an account from one trust domain authenticates to an asset in a separately-classified domain in a way that violates policy. Segments the network and investigates.

## Trigger

Severity: critical. Tags: lateral-movement.

## Steps

1. Apply network segmentation rule (action: http)
2. Investigate cross-domain movement (action: investigate)
3. Page on-call (action: notify). Message: Cross-domain lateral {{alert.user}}. Segmentation applied.
4. Open cross-domain ticket (action: create_ticket)
