---
documento: AWS remediation runbook: Create Access Logging Bucket
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/CreateAccessLoggingBucket.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Create Access Logging Bucket

## What does this document do?
Creates an S3 bucket for access logging.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* BucketName: (Required) Name of the bucket to create

## Steps

1. CreateAccessLoggingBucket (aws:executeScript)
2. TagResource (aws:executeScript)
