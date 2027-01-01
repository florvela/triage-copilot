---
documento: AWS remediation runbook: Set S3 Lifecycle Policy
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/SetS3LifecyclePolicy.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Set S3 Lifecycle Policy

## What does this document do?
This document sets an example lifecycle policy that transfers objects greater than 10 GB to S3 Intelligent Tiering after 90 days.
It is recommended to set lifecycle policies appropriate for the objects stored in your S3 bucket.
PutBucketLifecycleConfiguration API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* BucketName: (Required)  The name of the S3 bucket.

## Security Standards / Controls
* AFSBP v1.0.0:  S3.13

## Steps

1. SetS3LifecyclePolicy (aws:executeScript)
