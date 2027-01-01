---
documento: AWS remediation runbook: Set SSL Bucket Policy
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/SetSSLBucketPolicy.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Set SSL Bucket Policy

## What does this document do?
This document adds a bucket policy to require transmission over HTTPS for the given S3 bucket by adding a policy statement to the bucket policy.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* BucketName: (Required) Name of the bucket to modify.
* AccountId: (Required) Account to which the bucket belongs

## Output Parameters

* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: S3.5
* CIS v1.2.0:      n/a
* PCI:             S3.5

## Steps

1. Remediation (aws:executeScript)
