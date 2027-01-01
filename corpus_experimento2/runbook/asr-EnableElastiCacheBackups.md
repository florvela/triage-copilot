---
documento: AWS remediation runbook: Enable Elasti Cache Backups
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableElastiCacheBackups.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Elasti Cache Backups

## Overview
Enables automatic backups for an ElastiCache cluster or replication group by setting
SnapshotRetentionLimit. When invoked with Rollback=ROLLBACK, restores SnapshotRetentionLimit to its
pre-remediation value from a snapshot stored in S3.

## What does this document do?
Takes the SnapshotRetentionPeriod provided by Security Hub control ElastiCache.1 and enables automatic
backups for the given ElastiCache cluster/replication group. If the resource is a replication group with
Cluster Mode disabled, the first cluster listed in the group is used as the SnapshottingClusterId.

## Input Parameters
* ResourceARN: (Required) ARN of the ElastiCache cluster or replication group.
* SnapshotRetentionPeriod: (Required) Minimum snapshot retention period in days.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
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

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation SnapshotRetentionLimit to S3, then enables automatic backups by setting the target retention. When Rollback=ROLLBACK, restores the pre-remediation retention from the snapshot.
