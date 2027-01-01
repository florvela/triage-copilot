---
documento: Ransomware: C2 Beacon Block
fuente: playbook
tecnicas: T1071
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ransomware/ransomware-c2-block.playbook.json
licencia: MIT
---

# Ransomware: C2 Beacon Block

Triggered by C2 beaconing detections that match ransomware-family TTPs. Blocks C2 destinations at edge, isolates source host.

## Trigger

Severity: critical. Tags: ransomware.

## Steps

1. Enrich destination IP (action: enrich)
2. Block C2 destination (action: block_ip)
   On failure: abort
3. Isolate beaconing host (action: isolate_host)
   On failure: abort
4. Investigate ransomware C2 (action: investigate)
5. Notify SOC (action: notify). Message: C2 {{alert.dst_ip}} blocked. Host {{alert.host}} isolated.
6. Open C2 ticket (action: create_ticket)
