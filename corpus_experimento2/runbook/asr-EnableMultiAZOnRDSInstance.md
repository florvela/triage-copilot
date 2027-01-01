---
documento: AWS remediation runbook: Enable Multi AZ On RDS Instance
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableMultiAZOnRDSInstance.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Multi AZ On RDS Instance

## What does this document do?
This document enables MultiAZ on an RDS instance.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* RDSInstanceARN: (Required) ARN of the RDS instance to be modified.
* ApplyImmediately: (Optional) The MultiAZ on an RDS instance change is applied during the next maintenance window unless the ApplyImmediately parameter is enabled (true) for this request. By default, this parameter is disabled (false).

## Output Parameters
* EnableMultiAZ.DBInstance: The standard HTTP response from the ModifyDBInstance API.

## Steps

1. DescribeDBInstances (aws:executeAwsApi): Makes DescribeDBInstances API call using RDS DB instance resource identifiers to get DBInstanceIdentifier.
2. VerifyDBInstanceStatus (aws:assertAwsResourceProperty): Verifies if DB instance status is available before enabling MultiAZ.
3. EndIfMultiAZAlreadyEnabled (aws:branch): Checks if MultiAZ is not enabled on the DB instance. If not enabled, proceed with EnableMultiAZ step. Otherwise, end the flow.
4. EnableMultiAZ (aws:executeAwsApi): Makes ModifyDBInstance API call to enable MultiAZ on the RDS instance using the DBInstanceIdentifier from the previous step and MultiAZ as true.
5. VerifyMultiAZEnabled (aws:assertAwsResourceProperty): Verifies that the RDS Instance's `PendingModifiedValues.MultiAZ` value is `True`.
