---
documento: AWS remediation runbook: Enable S3 Bucket Versioning
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableS3BucketVersioning.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable S3 Bucket Versioning

## What does this document do?
This document enables versioning for an Amazon S3 bucket.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* BucketName: (Required) Name of the S3 bucket to enable versioning on.
* AccountId: (Required) Account to which the bucket belongs.

## Output Parameters
* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: S3.14

AIGenerated: "true"

## Steps

1. EnableBucketVersioning (aws:executeAwsApi)
2. VerifyRemediation (aws:assertAwsResourceProperty)
