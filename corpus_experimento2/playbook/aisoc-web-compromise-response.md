---
documento: Web Compromise: Defacement / Webshell Response
fuente: playbook
tecnicas: T1190, T1505.003
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/web-compromise/web-compromise-response.playbook.json
licencia: MIT
---

# Web Compromise: Defacement / Webshell Response

Triggered by WAF alert, IDS signature, or file-integrity alert indicating a compromised web server (webshell upload, defacement, or unauthorized content modification). Isolates the server, captures forensics, and initiates recovery workflow.

## Trigger

Severity: high, critical. Tags: web-compromise, webshell, defacement.

## Inputs

- host: Compromised web server hostname or IP
- webshell_path: Path of the detected webshell or modified file
- attacker_ip: Source IP of the attacker (from WAF / access logs)
- file_hash: Hash of the suspicious file

## Steps

1. Enrich attacker IP reputation (action: enrich)
2. Enrich file hash (webshell signature lookup) (action: enrich)
3. Block attacker IP at WAF/firewall (action: block_ip)
   Condition: inputs.attacker_ip != null
4. Trigger AV / malware scan on web server (action: run_av_scan)
5. Approval gate — isolate web server (action: approval). Message: Isolate web server '{{inputs.host}}' from network? This will take the site offline.
   On failure: abort
6. Isolate web server (EDR) (action: isolate_host)
   Condition: steps.approval_isolate.outcome == 'approved'
   On failure: abort
7. Snapshot disk for forensics (action: http)
8. Web compromise investigation (action: investigate)
9. Alert web / infra team (action: notify). Message: Web compromise on {{inputs.host}}. Attacker IP: {{inputs.attacker_ip}}. Host isolated: {{context.isolate_success}}.
10. Open web compromise ticket (action: create_ticket)
