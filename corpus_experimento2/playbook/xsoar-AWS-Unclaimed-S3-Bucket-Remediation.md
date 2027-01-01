---
documento: AWS - Unclaimed S3 Bucket Remediation
fuente: playbook
origen: https://raw.githubusercontent.com/demisto/content/4724931635fffea0cec3d38bbf82ed71087de355/Packs/AWS-Enrichment-Remediation/Playbooks/AWS_-_Unclaimed_S3_Bucket_Remediation_README.md
licencia: MIT
---

# AWS - Unclaimed S3 Bucket Remediation

The playbook will create the unclaimed S3 bucket.

## Dependencies
This playbook uses the following sub-playbooks, integrations, and scripts.

### Integrations
* AWS - S3

### Commands
* aws-s3-list-buckets
* aws-s3-create-bucket

## Playbook Inputs
---

| **Name** | **Description** | **Default Value** | **Required** |
| --- | --- | --- | --- |
| S3BucketName | Unclaimed S3 bucket name. |  | Required |
