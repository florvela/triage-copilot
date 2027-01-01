---
documento: AWS remediation runbook: Encrypt RDS Snapshot
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EncryptRDSSnapshot.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Encrypt RDS Snapshot

## What does this document do?
This document encrypts an RDS snapshot or cluster snapshot.

## Input Parameters
* SourceDBSnapshotIdentifier: (Required) The name of the unencrypted RDS snapshot. Note that this snapshot will be deleted as part of this document's execution.
* TargetDBSnapshotIdentifier: (Required) The name of the encrypted RDS snapshot to create.
* DBSnapshotType: (Required) The type of snapshot (DB or cluster).
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* KmsKeyId: (Optional) ID, ARN or Alias for the AWS KMS Customer-Managed Key (CMK) to use. If no key is specified, the default encryption key for snapshots (`alias/aws/rds`) will be used.

## Output Parameters
* CopyRdsSnapshotToEncryptedRdsSnapshot.EncryptedSnapshotId: The ID of the encrypted RDS snapshot.
* CopyRdsClusterSnapshotToEncryptedRdsClusterSnapshot.EncryptedClusterSnapshotId: The ID of the encrypted RDS cluster snapshot.

## Minimum Permissions Required
* `rds:CopyDBSnapshot`
* `rds:CopyDBClusterSnapshot`
* `rds:DescribeDBSnapshots`
* `rds:DescribeDBClusterSnapshots`
* `rds:DeleteDBSnapshot`
* `rds:DeleteDBClusterSnapshot`

### Key Permissions
If KmsKeyId is a Customer-Managed Key (CMK), then AutomationAssumeRole must have the following permissions on that key:
* `kms:DescribeKey`
* `kms:CreateGrant`

## Steps

1. ChooseSnapshotOrClusterSnapshot (aws:branch)
2. CopyRdsSnapshotToEncryptedRdsSnapshot (aws:executeAwsApi)
3. VerifyRdsEncryptedSnapshot (aws:waitForAwsResourceProperty)
4. DeleteUnencryptedRdsSnapshot (aws:executeAwsApi)
5. CopyRdsClusterSnapshotToEncryptedRdsClusterSnapshot (aws:executeAwsApi)
6. VerifyRdsEncryptedClusterSnapshot (aws:waitForAwsResourceProperty)
7. DeleteUnencryptedRdsClusterSnapshot (aws:executeAwsApi)
