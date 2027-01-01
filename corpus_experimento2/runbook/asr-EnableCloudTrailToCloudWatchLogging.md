---
documento: AWS remediation runbook: Enable Cloud Trail To Cloud Watch Logging
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCloudTrailToCloudWatchLogging.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Cloud Trail To Cloud Watch Logging

## What does this document do?
Enables CloudTrail logging to CloudWatch Logs by:
1. Creating or reusing an existing CloudWatch log group
2. Fixing S3 bucket policy with required SourceArn condition for security
3. Updating the CloudTrail to send logs to CloudWatch

This fixes the common "InsufficientS3BucketPolicyException" error by ensuring
the S3 bucket policy includes the AWS:SourceArn condition required by AWS.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* TrailName: (Required) The name of the CloudTrail to enable logging for.
* CloudWatchLogsRole: (Required) The ARN of the role that allows CloudTrail to log to CloudWatch.
* LogGroupName: (Required) The name of the CloudWatch Log Group for CloudTrail logs.

## Security Standards / Controls
* AWS FSBP v1.0.0:   N/A
* CIS v1.2.0:        2.4
* PCI:               CloudTrail.4

## Steps

1. CreateOrGetLogGroup (aws:executeScript): Create log group if it doesn't exist, or get existing log group ARN
2. FixCloudTrailBucketPolicy (aws:executeScript): Fix S3 bucket policy to allow CloudTrail access with SourceArn condition
3. ValidateBucketPolicy (aws:executeScript): Validate that S3 bucket policy is correctly configured for CloudTrail
4. UpdateTrailToCWLogs (aws:executeScript): Enable logging to CloudWatch Logs with enhanced error handling
