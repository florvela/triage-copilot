---
documento: AWS remediation runbook: Disable Public IP Auto Assign
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/DisablePublicIPAutoAssign.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Disable Public IP Auto Assign

## What does this document do?
This document disables public IP auto assignment on given subnet using
ModifySubnetAttribute API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SubnetARN: (Required)  The ARN of the Amazon EC2 Subnet.

## Security Standards / Controls
* AWS FSBP v1.0.0:  EC2.15

## Steps

1. DisablePublicIPAutoAssign (aws:executeScript)
