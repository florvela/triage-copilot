---
documento: AWS remediation runbook: S3 Block Denylist
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/S3BlockDenylist.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: S3 Block Denylist

## What does this document do?
This document adds an explicit DENY to the bucket policy to prevent cross-account access to specific sensitive API calls. By default these are s3:DeleteBucketPolicy, s3:PutBucketAcl, s3:PutBucketPolicy, s3:PutEncryptionConfiguration, and s3:PutObjectAcl.

A re-run rebuilds an existing ASR deny. With Rollback=ROLLBACK, it removes the ASR deny, or restores the one it replaced, from a snapshot in S3.

## Input Parameters
* BucketName: (Required) Bucket whose bucket policy is to be restricted.
* DenyList: (Required) List of permissions to be explicitly denied when the Principal contains a role or user in another account.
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

1. SnapshotRemediateOrRollback (aws:executeScript): Snapshots the pre-remediation bucket policy to S3, then appends an explicit cross-account deny statement (tagged with a stable Sid). When Rollback=ROLLBACK, removes it or restores the one it replaced.
