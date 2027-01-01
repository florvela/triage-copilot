---
documento: DDoS: Auth-Endpoint Credential Stuffing
fuente: playbook
tecnicas: T1110.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ddos/ddos-credential-stuffing-fraud.playbook.json
licencia: MIT
---

# DDoS: Auth-Endpoint Credential Stuffing

Triggered when /login takes a sustained spike of failed attempts. Combines DDoS + credential-stuffing response: WAF challenge, rate-limit, source-IP block.

## Trigger

Severity: high. Tags: ddos.

## Steps

1. Enable WAF challenge on /login (action: http)
2. Apply per-IP rate-limit (action: http)
3. Block top abusers (action: block_ip)
   On failure: abort
4. Investigate cred-stuffing campaign (action: investigate)
5. Notify SOC (action: notify). Message: Auth-endpoint credential stuffing on /login mitigated.
6. Open auth-DDoS ticket (action: create_ticket)
