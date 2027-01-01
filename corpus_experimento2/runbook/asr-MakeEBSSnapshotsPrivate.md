---
documento: AWS remediation runbook: Make EBS Snapshots Private
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/MakeEBSSnapshotsPrivate.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Make EBS Snapshots Private

## What does this document do?
This runbook works an the account level to remove public share on all EBS snapshots

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.

## Output Parameters

* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: EC2.1
* CIS v1.2.0:   n/a
* PCI:          EC2.1

## Steps

1. GetPublicSnapshotIds (aws:executeScript)
2. Remediation (aws:executeScript)
