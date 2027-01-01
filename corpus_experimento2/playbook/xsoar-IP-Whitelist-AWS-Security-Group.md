---
documento: IP Whitelist - AWS Security Group
fuente: playbook
origen: https://raw.githubusercontent.com/demisto/content/4724931635fffea0cec3d38bbf82ed71087de355/Packs/AWS-EC2/Playbooks/playbook-IP_Whitelist_-_AWS_Security_Group_README.md
licencia: MIT
---

# IP Whitelist - AWS Security Group

Sync a list of IP addresses to an AWS Security Group.

## Dependencies
This playbook uses the following sub-playbooks, integrations, and scripts.

### Integrations
* AWS - EC2
* AWS-EC2

### Scripts
* Set
* CompareLists

### Commands
* removeIndicatorField
* aws-ec2-describe-security-groups
* aws-ec2-revoke-security-group-ingress-rule
* setIndicator
* aws-ec2-authorize-security-group-ingress-rule

## Playbook Inputs
---

| **Name** | **Description** | **Default Value** | **Required** |
| --- | --- | --- | --- |
| Indicator Query | Indicators matching the indicator query will be used as playbook input |  | Optional |
| IP | IP addresses to set in the allow list |  | Required |
| SecurityGroupName | Name of the AWS Security Group to update |  | Required |
| IndicatorTagName | Name of the Indicator Tag to apply to any IPs allowed by this playbook. | AWS_IP_Whitelist | Required |
