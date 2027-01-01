---
documento: BEC: Malicious Inbox Rule Removed
fuente: playbook
tecnicas: T1564.008
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/bec/bec-inbox-rule-malicious.playbook.json
licencia: MIT
---

# BEC: Malicious Inbox Rule Removed

Triggered when a forwarding/filter rule is created that hides vendor or finance keywords. Removes the rule and resets creds.

## Trigger

Severity: high, critical. Tags: bec.

## Steps

1. Enrich rule details (action: enrich)
2. Delete malicious inbox rule (action: http)
3. Revoke active sessions (action: http)
4. Investigate BEC chain (action: investigate)
5. Notify finance team (action: notify). Message: BEC rule removed for {{alert.user}}. Validate any vendor changes in the last 7d.
6. Open BEC ticket (action: create_ticket)
