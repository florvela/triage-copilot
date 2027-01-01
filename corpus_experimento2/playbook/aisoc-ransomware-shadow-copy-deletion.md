---
documento: Ransomware: Shadow Copy Deletion Detected
fuente: playbook
tecnicas: T1490
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ransomware/ransomware-shadow-copy-deletion.playbook.json
licencia: MIT
---

# Ransomware: Shadow Copy Deletion Detected

Triggered on `vssadmin delete shadows` or wmic shadowcopy delete. Pre-encryption signal — isolate fast and verify backups.

## Trigger

Severity: critical. Tags: ransomware.

## Steps

1. Isolate host (EDR) (action: isolate_host)
   On failure: abort
2. Verify last successful backup (action: http)
3. Forensic investigation (action: investigate)
4. Notify backup team (action: notify). Message: Shadow-copy deletion on {{alert.host}}. Last backup: {{context.last_backup_at}}.
5. Open ransomware ticket (action: create_ticket)
