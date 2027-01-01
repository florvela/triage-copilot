---
documento: Insider: Source-Code Exfil
fuente: playbook
tecnicas: T1567
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/insider-risk/insider-source-code-exfil.playbook.json
licencia: MIT
---

# Insider: Source-Code Exfil

Triggered when a developer pushes private source to a personal remote or pastebin-like target. Blocks dest, pages eng-leadership.

## Trigger

Severity: critical. Tags: insider-risk.

## Steps

1. Enrich destination (action: enrich)
2. Block destination at proxy (action: http)
3. Investigate exfil chain (action: investigate)
4. Page eng-leadership (action: notify). Message: Source-code exfil suspected from {{alert.user}} to {{alert.dst_host}}.
5. Open exfil ticket (action: create_ticket)
