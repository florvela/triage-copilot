---
documento: AWS remediation runbook: Make RDS Snapshot Private
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/MakeRDSSnapshotPrivate.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Make RDS Snapshot Private

## What does this document do?
This runbook removes public access to an RDS Snapshot

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* DBSnapshotId: identifier of the public snapshot
* DBSnapshotType: snapshot or cluster-snapshot

## Output Parameters

* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: RDS.1
* CIS v1.2.0:   n/a
* PCI:          RDS.1

## Steps

1. MakeRDSSnapshotPrivate (aws:executeScript)
