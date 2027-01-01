---
documento: BEC: M365 / Workspace Token Theft
fuente: playbook
tecnicas: T1539
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/bec/bec-token-theft.playbook.json
licencia: MIT
---

# BEC: M365 / Workspace Token Theft

Triggered when a refresh token is observed from a new ASN with no interactive sign-in. Revokes refresh tokens and forces MFA.

## Trigger

Severity: critical. Tags: bec.

## Steps

1. Enrich ASN reputation (action: enrich)
2. Revoke refresh tokens (action: http)
3. Force MFA re-enrollment (action: http)
4. Investigate token-theft chain (action: investigate)
5. Page on-call (action: notify). Message: Refresh-token theft suspected for {{alert.user}}. Tokens revoked.
6. Open BEC token ticket (action: create_ticket)
