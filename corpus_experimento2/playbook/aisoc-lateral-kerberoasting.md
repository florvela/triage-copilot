---
documento: Lateral: Kerberoasting
fuente: playbook
tecnicas: T1558.003
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/lateral-movement/lateral-kerberoasting.playbook.json
licencia: MIT
---

# Lateral: Kerberoasting

Triggered by abnormal SPN-ticket request volume from a single user. Resets impacted service-account credentials.

## Trigger

Severity: high. Tags: lateral-movement.

## Steps

1. Investigate kerberoasting (action: investigate)
2. Reset impacted SVC accounts (action: http)
3. Disable suspect user (action: http)
4. Page identity team (action: notify). Message: Kerberoasting by {{alert.user}}. SVC accounts reset.
5. Open kerberoast ticket (action: create_ticket)
