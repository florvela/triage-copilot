---
documento: Insider: Privilege Misuse
fuente: playbook
tecnicas: T1078.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/insider-risk/insider-privilege-misuse.playbook.json
licencia: MIT
---

# Insider: Privilege Misuse

Triggered when a privileged account performs actions outside its approved JIT window. Revokes privilege and pages HR-Sec.

## Trigger

Severity: high, critical. Tags: insider-risk.

## Steps

1. Revoke privileged role (action: http)
2. Investigate privilege misuse (action: investigate)
3. Page HR-Sec (action: notify). Message: Privilege misuse by {{alert.user}} ({{alert.role}}). Role revoked.
4. Open privilege-misuse ticket (action: create_ticket)
