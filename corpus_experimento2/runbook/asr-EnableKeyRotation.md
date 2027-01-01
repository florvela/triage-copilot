---
documento: AWS remediation runbook: Enable Key Rotation
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableKeyRotation.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Key Rotation

## What does this document do?
This document enables automatic key rotation for the given AWS Key Management Service (KMS) symmetric customer master key(CMK) using EnableKeyRotation API.

When invoked with Rollback=ROLLBACK, it restores the key rotation setting to its pre-remediation state using a snapshot stored in S3.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* KeyId: (Required) The Key ID of the AWS KMS symmetric CMK.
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

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation key rotation state to S3, then enables key rotation. When Rollback=ROLLBACK, restores the pre-remediation state from the snapshot.
