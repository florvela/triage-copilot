---
documento: AWS remediation runbook: Enable Copy Tags To Snapshot On RDS Cluster
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCopyTagsToSnapshotOnRDSCluster.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Copy Tags To Snapshot On RDS Cluster

## What does this document do?
Enables CopyTagsToSnapshot on an Amazon RDS cluster using the
ModifyDBCluster API.

When invoked with Rollback=ROLLBACK, it restores CopyTagsToSnapshot to its pre-remediation
state using a snapshot stored in S3.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* RDSClusterARN: (Required) ARN of the Amazon RDS Cluster.
* ApplyImmediately: (Optional) Whether modifications are applied immediately.
* Rollback: (Optional) Set to ROLLBACK to execute rollback instead of remediation.
* ExecutionId: (Optional) Original SSM Automation execution ID for snapshot lookup during rollback.
* ControlExecutionId: (Optional) Level 1 (control runbook) execution ID, used as S3 snapshot key during remediation.
* SnapshotVersionId: (Optional) S3 version ID of the snapshot object, used for tamper-proof reads during rollback.
* RemediationConfigBucket: (Optional) S3 bucket name for snapshot storage.

## Output Parameters
* SnapshotRemediateOrRollback.snapshotStored
* SnapshotRemediateOrRollback.rollbackDescription
* SnapshotRemediateOrRollback.snapshotVersionId
* SnapshotRemediateOrRollback.Message
* SnapshotRemediateOrRollback.Status

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation CopyTagsToSnapshot state to S3, then enables it. When Rollback=ROLLBACK, restores the pre-remediation state from the snapshot.
