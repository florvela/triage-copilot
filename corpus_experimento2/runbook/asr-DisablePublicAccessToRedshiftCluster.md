---
documento: AWS remediation runbook: Disable Public Access To Redshift Cluster
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/DisablePublicAccessToRedshiftCluster.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Disable Public Access To Redshift Cluster

## What does this document do?
The runbook disables public accessibility for the Amazon Redshift cluster you specify using the [ModifyCluster]
(https://docs.aws.amazon.com/redshift/latest/APIReference/API_ModifyCluster.html) API.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* ClusterIdentifier: (Required) The unique identifier of the cluster you want to disable the public accessibility.

## Output Parameters
* DisableRedshiftPubliclyAccessible.Response: The standard HTTP response from the ModifyCluster API call.

## Steps

1. DisableRedshiftPubliclyAccessible (aws:executeAwsApi): Disables public accessibility for the cluster specified in the ClusterIdentifer parameter.
2. WaitForRedshiftClusterAvailability (aws:waitForAwsResourceProperty): Waits for the state of the cluster to change to available.
3. VerifyRedshiftPubliclyAccessible (aws:assertAwsResourceProperty): Confirms the public accessibility setting is disabled on the cluster.
