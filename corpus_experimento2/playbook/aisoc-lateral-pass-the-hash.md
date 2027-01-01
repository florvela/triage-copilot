---
documento: Lateral: Pass-The-Hash
fuente: playbook
tecnicas: T1550.002
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/lateral-movement/lateral-pass-the-hash.playbook.json
licencia: MIT
---

# Lateral: Pass-The-Hash

Triggered by NTLM relay / PTH detection. Disables the user and isolates source + destination.

## Trigger

Severity: critical. Tags: lateral-movement.

## Steps

1. Disable account (action: http)
2. Isolate source host (action: isolate_host)
   On failure: abort
3. Isolate destination host (action: isolate_host)
   On failure: abort
4. Investigate PTH chain (action: investigate)
5. Page on-call (action: notify). Message: PTH detected: {{alert.user}} {{alert.src_host}} -> {{alert.dst_host}}. Account disabled.
6. Open PTH ticket (action: create_ticket)
