---
documento: AWS remediation runbook: Enable Enhanced Monitoring On RDS Instance
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableEnhancedMonitoringOnRDSInstance.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Enhanced Monitoring On RDS Instance

## What does this document do?
This document enables Enhanced Monitoring on a given Amazon RDS instance using the ModifyDBInstance API.

When invoked with Rollback=ROLLBACK, it restores the MonitoringInterval to its
pre-remediation state using a snapshot stored in S3.

## Input Parameters
* RDSInstanceARN: (Required) ARN of the Amazon RDS instance for which Enhanced Monitoring needs to be enabled.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* MonitoringInterval: (Optional) The interval, in seconds, between points when Enhanced Monitoring metrics are collected. Valid Values: 1, 5, 10, 15, 30, 60. Default: 60.
* MonitoringRoleArn: (Required) The ARN for the IAM role that permits RDS to send enhanced monitoring metrics to Amazon CloudWatch Logs.
* ApplyImmediately: (Optional) Whether modifications are applied immediately.
* Rollback: (Optional) Set to ROLLBACK to execute rollback instead of remediation.
* ExecutionId: (Optional) Original SSM Automation execution ID for snapshot lookup during rollback.
* ControlExecutionId: (Optional) Level 1 control-runbook execution ID, used as the S3 snapshot key during remediation.
* SnapshotVersionId: (Optional) S3 version ID of the snapshot object, used for tamper-proof reads during rollback.
* RemediationConfigBucket: (Optional) S3 bucket name for snapshot storage.

## Output Parameters
* SnapshotRemediateOrRollback.snapshotStored
* SnapshotRemediateOrRollback.rollbackDescription
* SnapshotRemediateOrRollback.snapshotVersionId
* SnapshotRemediateOrRollback.Message
* SnapshotRemediateOrRollback.Status

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation MonitoringInterval to S3, then enables Enhanced Monitoring by setting the target interval. When Rollback=ROLLBACK, restores the pre-remediation interval from the snapshot.
