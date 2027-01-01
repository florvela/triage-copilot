---
documento: Cloud: GKE Cluster Anonymous Auth
fuente: playbook
tecnicas: T1190
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-gke-anonymous.playbook.json
licencia: MIT
---

# Cloud: GKE Cluster Anonymous Auth

Triggered when GKE cluster is configured to allow anonymous Kubernetes API access. Disables anonymous and audits.

## Trigger

Severity: high, critical. Tags: cloud-misconfig.

## Steps

1. Disable anonymous auth (action: http)
2. Audit anonymous-window calls (action: investigate)
3. Page platform team (action: notify). Message: GKE {{alert.cluster}} anonymous disabled.
4. Open GKE-anon ticket (action: create_ticket)
