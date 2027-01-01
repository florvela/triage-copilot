---
documento: ATO: Session Token Theft — Revoke & Isolate
fuente: playbook
tecnicas: T1539
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/account-takeover/ato-session-token-theft.playbook.json
licencia: MIT
---

# ATO: Session Token Theft — Revoke & Isolate

Triggered when an authenticated session is observed from a new device + new geo simultaneously. Revokes all tokens and isolates the originating endpoint if known.

## Trigger

Severity: critical. Tags: account-takeover.

## Steps

1. Enrich session context (action: enrich)
2. Revoke all sessions for user (action: http)
3. Investigate token-theft chain (action: investigate)
4. Isolate originating endpoint (action: isolate_host)
   On failure: abort
5. Page on-call (action: notify). Message: Session theft suspected for {{alert.user}}. Tokens revoked, host {{alert.host}} isolated.
6. Open P1 ATO ticket (action: create_ticket)
