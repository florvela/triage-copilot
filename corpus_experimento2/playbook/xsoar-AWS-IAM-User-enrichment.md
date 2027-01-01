---
documento: AWS IAM - User enrichment
fuente: playbook
origen: https://raw.githubusercontent.com/demisto/content/4724931635fffea0cec3d38bbf82ed71087de355/Packs/AWS-IAM/Playbooks/playbook-AWS_IAM_-_User_enrichment_README.md
licencia: MIT
---

# AWS IAM - User enrichment

Enrich AWS IAM user information from AWS Identity and Access Management.
- List user access keys
- Get user information

## Dependencies
This playbook uses the following sub-playbooks, integrations, and scripts.

### Integrations
* AWS - IAM

### Commands
* aws-iam-get-user
* aws-iam-list-access-keys-for-user

## Playbook Inputs
---

| **Name** | **Description** | **Default Value** | **Required** |
| --- | --- | --- | --- |
| username | Name of the AWS IAM user to enrich. |  | Optional |
