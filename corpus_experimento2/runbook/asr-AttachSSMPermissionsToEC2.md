---
documento: AWS remediation runbook: Attach SSM Permissions To EC2
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/AttachSSMPermissionsToEC2.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Attach SSM Permissions To EC2

## What does this document do?
This document adds the necessary permissions for SSM to begin managing the EC2 Instance.
If the EC2 instance has an existing instance profile, it will add SSM permissions to the existing role if they are not already present.
If the EC2 instance does not have an existing instance profile, it will attach a new profile and role with the correct permissions.

## Input Parameters
* InstanceArn: (Required) EC2 Instance ARN
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Security Standards / Controls
* AWS FSBP v1.0.0:   SSM.1
* PCI:            PCI.SSM.3

## Output Parameters
* AttachSSMPermissionsToEC2.Output

## Steps

1. AttachSSMPermissionsToEC2 (aws:executeScript): Remediation Adds necessary permissions for SSM to begin managing the EC2 Instance.
