---
documento: AWS remediation runbook: Enable Dynamo DB Deletion Protection
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableDynamoDBDeletionProtection.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Dynamo DB Deletion Protection

## Overview
This document enables deletion protection on a DynamoDB Table.

When invoked with Rollback=ROLLBACK, it restores the deletion protection
setting to its pre-remediation state using a snapshot stored in S3.

## Pre-requisites
None.

## What does this document do?
Enables deletion protection on the given DynamoDB Table.

## Input Parameters
* ResourceArn: (Required) The DynamoDB Table resource ARN.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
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
