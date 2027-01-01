---
documento: AWS remediation runbook: Enable Automatic Version Upgrade On Redshift Cluster
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAutomaticVersionUpgradeOnRedshiftCluster.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Automatic Version Upgrade On Redshift Cluster

## What does this document do?
The runbook enables automatic version upgrade on a Redshift cluster.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* ClusterIdentifier: (Required) The unique identifier of the cluster.
* AllowVersionUpgrade: (Optional) Whether to allow version upgrade on the cluster.

## Output Parameters
* EnableAutomaticVersionUpgrade.Response: The response of the API call to enable automatic version upgrade on the cluster.

## Steps

1. EnableAutomaticVersionUpgrade (aws:executeAwsApi)
2. WaitForClusterAvailability (aws:waitForAwsResourceProperty)
3. CastAllowVersionUpgradeToString (aws:executeScript)
4. VerifyAutomaticVersionUpgrade (aws:assertAwsResourceProperty)
