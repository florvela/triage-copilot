---
documento: AWS remediation runbook: Enable RDS Instance Deletion Protection
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableRDSInstanceDeletionProtection.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable RDS Instance Deletion Protection

## What does this document do?
This document enables `Deletion Protection` on a given Amazon RDS instance using the ModifyDBInstance API.

When invoked with Rollback=ROLLBACK, it restores the deletion protection setting
to its pre-remediation state using a snapshot stored in S3.

## Input Parameters
* RDSInstanceARN: (Required) Amazon RDS Instance ARN for which deletion protection needs to be enabled.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* ApplyImmediately: (Optional) Whether modifications are applied immediately.
* Rollback: (Optional) Set to ROLLBACK to execute rollback instead of remediation.
* ExecutionId: (Optional) Original SSM Automation execution ID for snapshot lookup during rollback.
* RemediationConfigBucket: (Optional) S3 bucket name for snapshot storage.

## Output Parameters
* SnapshotRemediateOrRollback.snapshotStored
* SnapshotRemediateOrRollback.rollbackDescription
* SnapshotRemediateOrRollback.snapshotVersionId
* SnapshotRemediateOrRollback.Message
* SnapshotRemediateOrRollback.Status

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation deletion-protection state to S3, then enables deletion protection. When Rollback=ROLLBACK, restores the pre-remediation state from the snapshot.
