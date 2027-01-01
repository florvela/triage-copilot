---
documento: AWS remediation runbook: Remove Unused Secret
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RemoveUnusedSecret.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Remove Unused Secret

## What does this document do?
This document deletes a secret that has been unused for the number of days specified in the unusedForDays parameter (Default: 90 days).
There is a 30 day period to recover the secret after it is deleted.
DeleteSecret API.

When invoked with Rollback=ROLLBACK, it cancels the scheduled deletion (restores the secret) using a snapshot stored in S3.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SecretARN: (Required) The ARN of the Secrets Manager secret.
* UnusedForDays: (Optional) Maximum number of days that a secret can remain unused.
* Rollback: (Optional) Set to ROLLBACK to execute rollback instead of remediation.
* ExecutionId: (Optional) Original SSM Automation execution ID for snapshot lookup during rollback.
* ControlExecutionId: (Optional) Level 1 (control runbook) execution ID, used as S3 snapshot key during remediation.
* SnapshotVersionId: (Optional) S3 version ID of the snapshot object, used for tamper-proof reads during rollback.
* RemediationConfigBucket: (Optional) S3 bucket name for snapshot storage.

## Security Standards / Controls
* AFSBP v1.0.0:  SecretsManager.3

## Output Parameters
* SnapshotRemediateOrRollback.snapshotStored
* SnapshotRemediateOrRollback.rollbackDescription
* SnapshotRemediateOrRollback.snapshotVersionId
* SnapshotRemediateOrRollback.Message
* SnapshotRemediateOrRollback.Status

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation deletion state to S3, then deletes the unused secret with a 30-day recovery window. When Rollback=ROLLBACK, cancels that scheduled deletion using the snapshot.
