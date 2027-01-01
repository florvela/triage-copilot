---
documento: AWS remediation runbook: Enable Automatic Snapshots On Redshift Cluster
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAutomaticSnapshotsOnRedshiftCluster.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Automatic Snapshots On Redshift Cluster

## What does this document do?
The runbook enables automatic snapshots on a Redshift cluster.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* ClusterIdentifier: (Required) The unique identifier of the cluster.
* RetentionPeriod: (Optional) The minimum retention period for the automatic snapshots in days.

## Output Parameters
* QueryRetentionPeriod.CurrentRetentionPeriod: The retention period of the cluster in days at the start of the automation.
* ModifyRetentionPeriod.Response: The response of the API call to modify the retention period of the cluster.

## Steps

1. QueryRetentionPeriod (aws:executeAwsApi)
2. ChooseModifyRetentionPeriod (aws:branch)
3. CastCurrentRetentionPeriodToString (aws:executeScript)
4. VerifyCurrentRetentionPeriod (aws:assertAwsResourceProperty)
5. ModifyRetentionPeriod (aws:executeAwsApi)
6. WaitForClusterAvailability (aws:waitForAwsResourceProperty)
7. CastRetentionPeriodToString (aws:executeScript)
8. VerifyModifiedRetentionPeriod (aws:assertAwsResourceProperty)
