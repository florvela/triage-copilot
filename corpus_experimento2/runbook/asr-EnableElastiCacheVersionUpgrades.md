---
documento: AWS remediation runbook: Enable Elasti Cache Version Upgrades
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableElastiCacheVersionUpgrades.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Elasti Cache Version Upgrades

## Overview
This document enables automatic minor version upgrades for the given ElastiCache cluster.

When invoked with Rollback=ROLLBACK, it restores the automatic minor version upgrade
setting to its pre-remediation state using a snapshot stored in S3.

## Pre-requisites
The cluster engine must be Valkey 7.2 or Redis OSS engine version 6.0 or later.

## What does this document do?
Updates the given ElastiCache cluster to enable automatic minor version upgrades.

## Input Parameters
* ClusterId: (Required) ID of the ElastiCache cluster.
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

1. SnapshotRemediateOrRollback (aws:executeScript): Captures the pre-remediation AutoMinorVersionUpgrade state to S3, then enables automatic minor version upgrades. When Rollback=ROLLBACK, restores the pre-remediation state from the snapshot.
