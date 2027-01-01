---
documento: AWS remediation runbook: Enable SSM Document Block Public Sharing
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableSSMDocumentBlockPublicSharing.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable SSM Document Block Public Sharing

## What does this document do?
This document enables the block public sharing setting for AWS Systems Manager documents at the account level.
This prevents any SSM documents in the account from being shared publicly.

When invoked with Rollback=ROLLBACK, it restores the block-public-sharing setting to its
pre-remediation state using a snapshot stored in S3.

## Input Parameters
* AccountId: (Required) AWS Account ID where the setting will be enabled.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* Rollback: (Optional) Set to ROLLBACK to execute rollback instead of remediation.
* ExecutionId: (Optional) Original SSM Automation execution ID for snapshot lookup during rollback.
* ControlExecutionId: (Optional) Level 1 (control runbook) execution ID, used as the S3 snapshot key during remediation.
* SnapshotVersionId: (Optional) S3 version ID of the snapshot object, used for tamper-proof reads during rollback.
* RemediationConfigBucket: (Optional) S3 bucket name for snapshot storage.

## Output Parameters
* SnapshotRemediateOrRollback.snapshotStored
* SnapshotRemediateOrRollback.rollbackDescription
* SnapshotRemediateOrRollback.snapshotVersionId
* SnapshotRemediateOrRollback.Message
* SnapshotRemediateOrRollback.Status

## Security Control
* SSM.7 - SSM documents should have the block public sharing setting enabled

## Steps

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation block-public-sharing setting to S3, then enables it (sets the SSM account service setting to Disable). When Rollback=ROLLBACK, restores the pre-remediation state from the snapshot.
