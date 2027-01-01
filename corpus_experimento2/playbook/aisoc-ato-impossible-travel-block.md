---
documento: ATO: Impossible Travel — Block & Reset
fuente: playbook
tecnicas: T1078
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/account-takeover/ato-impossible-travel-block.playbook.json
licencia: MIT
---

# ATO: Impossible Travel — Block & Reset

Triggered by impossible-travel detections. Blocks the source IP, force-revokes active sessions for the user, and requires human approval before forcing a password reset.

## Trigger

Severity: high, critical. Tags: account-takeover.

## Steps

1. Geo-enrich source IP (action: enrich)
2. Investigate user activity (action: investigate)
3. Block source IP at edge (action: block_ip)
   On failure: abort
4. Revoke active sessions (action: http)
5. Notify user via email (action: notify). Message: Suspicious sign-in from {{alert.source_ip}} blocked. Reset your password.
6. Wait for human approval (action: approval)
   On failure: abort
7. Force password reset (action: http)
8. Open ATO investigation ticket (action: create_ticket)
9. Close if false positive (action: close_case)
   Condition: {'field': 'verdict', 'operator': 'eq', 'value': 'false_positive'}
