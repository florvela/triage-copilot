---
documento: AWS remediation runbook: Enable Encryption For SNS Topic
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableEncryptionForSNSTopic.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Encryption For SNS Topic

## What does this document do?
This document enables encryption on a given Amazon SNS topic using the
SetTopicAttributes API.

When invoked with Rollback=ROLLBACK, it restores the topic's KmsMasterKeyId to its
pre-remediation state using a snapshot stored in S3 (an originally-unencrypted topic is
restored by clearing the key).

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* TopicArn: (Required) The ARN of the Amazon SNS Topic.
* KmsKeyArn: (Required) The ARN of AWS KMS Key.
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

## Security Standards / Controls
* AWS FSBP v1.0.0:   SNS.1

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation KmsMasterKeyId to S3, then enables encryption. When Rollback=ROLLBACK, restores the pre-remediation KmsMasterKeyId from the snapshot.
