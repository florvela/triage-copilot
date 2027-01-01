---
documento: Cloud: S3 Bucket Public — Re-private & Audit
fuente: playbook
tecnicas: T1530
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-misconfig/cloud-s3-public.playbook.json
licencia: MIT
---

# Cloud: S3 Bucket Public — Re-private & Audit

Triggered by `s3-public-bucket` detection. Sets bucket private, enables Block Public Access, and audits last 7d access logs.

## Trigger

Severity: high, critical. Tags: cloud-misconfig.

## Steps

1. Set bucket private (action: http)
2. Enable Block Public Access (action: http)
3. Audit last 7d S3 access (action: investigate)
4. Notify cloud team (action: notify). Message: S3 {{alert.bucket}} re-privatized.
5. Open cloud ticket (action: create_ticket)
