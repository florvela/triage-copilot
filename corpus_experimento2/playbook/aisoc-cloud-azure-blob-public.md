---
documento: Cloud: Azure Blob Container Public
fuente: playbook
tecnicas: T1530
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-azure-blob-public.playbook.json
licencia: MIT
---

# Cloud: Azure Blob Container Public

Triggered when an Azure Storage container is set to public. Reverts to private and audits.

## Trigger

Severity: high. Tags: cloud-misconfig.

## Steps

1. Set container private (action: http)
2. Audit blob access (action: investigate)
3. Notify cloud team (action: notify). Message: Azure {{alert.container}} re-privatized.
4. Open Azure ticket (action: create_ticket)
