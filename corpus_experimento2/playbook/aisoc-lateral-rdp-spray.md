---
documento: Lateral: RDP Spray
fuente: playbook
tecnicas: T1021.001
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/lateral-movement/lateral-rdp-spray.playbook.json
licencia: MIT
---

# Lateral: RDP Spray

Triggered when one host opens RDP to >N hosts in <T window. Blocks the source IP, isolates host, investigates.

## Trigger

Severity: high. Tags: lateral-movement.

## Steps

1. Block source IP (action: block_ip)
   On failure: abort
2. Isolate source host (action: isolate_host)
   On failure: abort
3. Investigate RDP spray (action: investigate)
4. Notify SOC (action: notify). Message: RDP spray from {{alert.src_host}} blocked.
5. Open RDP-spray ticket (action: create_ticket)
