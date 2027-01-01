---
documento: AWS remediation runbook: Enable Redshift Cluster Audit Logging
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableRedshiftClusterAuditLogging.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Redshift Cluster Audit Logging

## What does this document do?
This automation document enables audit logging on the Amazon Redshift cluster using EnableLogging API call with given bucket name and s3 key prefix.

## Input Parameters
* ClusterIdentifier: (Required) The unique identifier of the Amazon Redshift cluster on which logging to be started.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* BucketName: (Required) The name of an existing Amazon S3 bucket where the log files are to be stored.
* S3KeyPrefix: (Optional) The prefix applied to the log file names.

## Output Parameters
* EnableLoggingWithPrefix.Response: Standard HTTP response of the EnableLogging API.
* EnableLoggingWithoutPrefix.Response: Standard HTTP response of the EnableLogging API.

## Steps

1. CheckS3KeyPrefix (aws:branch): Checks whether S3KeyPrefix provided in the input parameters.
2. EnableLoggingWithoutPrefix (aws:executeAwsApi): Enables logging on the given Amazon Redshift cluster using the EnableLogging API with given bucket name in input parameters.
3. EnableLoggingWithPrefix (aws:executeAwsApi): Enables logging on the given Amazon Redshift cluster using the EnableLogging API with given bucket name and s3 key prefix in input parameters.
4. AssertClusterBucketPrefix (aws:assertAwsResourceProperty): Verifies whether the value of the "S3KeyPrefix" parameter is used for logging for the given Amazon Redshift cluster.
5. AssertClusterLoggingEnabled (aws:assertAwsResourceProperty): Verifies whether the "LoggingEnabled" property is set to "True" for the given Amazon Redshift cluster.
6. AssertClusterLoggingBucket (aws:assertAwsResourceProperty): Checks whether the value of the "BucketName" parameter is used for the audit logging configuration of the given Amazon Redshift cluster.
