---
documento: Lateral: PsExec / Remote Service Creation
fuente: playbook
tecnicas: T1021.002
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/lateral-movement/lateral-psexec-detected.playbook.json
licencia: MIT
---

# Lateral: PsExec / Remote Service Creation

Triggered by remote service creation patterns indicative of PsExec / Impacket. Isolates target and source, investigates.

## Trigger

Severity: high, critical. Tags: lateral-movement.

## Steps

1. Isolate target host (action: isolate_host)
   On failure: abort
2. Isolate source host (action: isolate_host)
   On failure: abort
3. Investigate lateral chain (action: investigate)
4. Page on-call (action: notify). Message: PsExec lateral {{alert.src_host}} -> {{alert.dst_host}}. Both isolated.
5. Open lateral ticket (action: create_ticket)
