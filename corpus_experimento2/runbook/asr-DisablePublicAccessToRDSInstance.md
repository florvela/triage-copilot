---
documento: AWS remediation runbook: Disable Public Access To RDS Instance
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/DisablePublicAccessToRDSInstance.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Disable Public Access To RDS Instance

## What does this document do?
The runbook disables public accessibility for the Amazon RDS database instance you specify using
the ModifyDBInstance API.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* RDSInstanceARN: (Required) ARN for the DB instance you want to disable public accessibility.

## Output Parameters
* DisablePubliclyAccessibleOnRDS.Response: The standard HTTP response from the ModifyDBInstance API.

## Troubleshooting
* ModifyDBInstance isn't supported for a DB instance in a Multi-AZ DB Cluster.
- This remediation will not work on an instance within a MySQL or PostgreSQL Multi-AZ Cluster due to limitations with the RDS API.

## Steps

1. GetRDSInstanceIdentifier (aws:executeAwsApi): Gathers the DB instance identifier from the DB instance resource identifier.
2. VerifyDBInstanceStatus (aws:assertAwsResourceProperty): Verifies the DB instances is in an AVAILABLE state.
3. DisablePubliclyAccessibleOnRDS (aws:executeAwsApi): Disables public accessibility on your DB instance.
4. WaitForDBInstanceStatusToModify (aws:waitForAwsResourceProperty): Waits for the DB instance to change to a MODIFYING state.
5. WaitForDBInstanceStatusToAvailableAfterModify (aws:waitForAwsResourceProperty): Waits for the DB instance to change to an AVAILABLE state
6. VerifyDBInstancePubliclyAccess (aws:assertAwsResourceProperty): Confirms public accessibility is disabled on the DB instance.
