---
documento: ATO: Suspicious OAuth Grant — Revoke & Investigate
fuente: playbook
tecnicas: T1528
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/account-takeover/ato-suspicious-oauth-grant.playbook.json
licencia: MIT
---

# ATO: Suspicious OAuth Grant — Revoke & Investigate

Triggered when a user grants a new OAuth scope to an unfamiliar third-party app. Revokes the grant and investigates.

## Trigger

Severity: medium, high. Tags: account-takeover.

## Steps

1. Enrich OAuth client reputation (action: enrich)
2. Investigate scope and lineage (action: investigate)
3. Revoke OAuth grant (action: http)
4. Notify user (action: notify). Message: Removed OAuth grant for {{alert.oauth_client_app_name}}. Re-add only if intentional.
5. Open OAuth-abuse ticket (action: create_ticket)
