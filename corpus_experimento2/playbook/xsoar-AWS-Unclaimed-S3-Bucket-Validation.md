---
documento: AWS - Unclaimed S3 Bucket Validation
fuente: playbook
origen: https://raw.githubusercontent.com/demisto/content/4724931635fffea0cec3d38bbf82ed71087de355/Packs/AWS-Enrichment-Remediation/Playbooks/AWS_-_Unclaimed_S3_Bucket_Validation_README.md
licencia: MIT
---

# AWS - Unclaimed S3 Bucket Validation

The playbook sends a HTTP get response to the hostname and validates if there is missing bucket information.

## Dependencies
This playbook uses the following sub-playbooks, integrations, and scripts.

### Scripts
* Set
* http

## Playbook Inputs
---

| **Name** | **Description** | **Default Value** | **Required** |
| --- | --- | --- | --- |
| RemoteHostname | Remote hostname in an incident/alert.  | alert.hostname | Required |

## Playbook Outputs
---

| **Path** | **Description** | **Type** |
| --- | --- | --- |
| S3BucketName | This is the bucket name extracted from HTTP response body. | unknown |
