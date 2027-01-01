---
documento: Cloud: Over-Privileged IAM — Detach & Review
fuente: playbook
tecnicas: T1078.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-iam-overpriv.playbook.json
licencia: MIT
---

# Cloud: Over-Privileged IAM — Detach & Review

Triggered when IAM Access Analyzer flags an over-privileged role. Detaches the policy and opens an owner-review ticket.

## Trigger

Severity: medium, high. Tags: cloud-misconfig.

## Steps

1. Detach over-privileged policy (action: http)
2. Investigate access usage (action: investigate)
3. Notify role owner (action: notify). Message: Policy {{alert.policy}} detached from {{alert.role}}. Re-add only the minimum needed.
4. Owner-review ticket (action: create_ticket)
