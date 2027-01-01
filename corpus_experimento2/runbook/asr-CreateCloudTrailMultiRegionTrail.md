---
documento: AWS remediation runbook: Create Cloud Trail Multi Region Trail
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/CreateCloudTrailMultiRegionTrail.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Create Cloud Trail Multi Region Trail

## What does this document do?
Creates a multi-region trail with KMS encryption and enables CloudTrail
Note: this remediation will create a NEW trail.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* KMSKeyArn (from SSM): Arn of the KMS key to be used to encrypt data

## Security Standards / Controls
* AWS FSBP v1.0.0:   CloudTrail.1
* CIS v1.2.0:     2.1
* PCI:            CloudTrail.2

## Steps

1. CreateLoggingBucket (aws:executeScript)
2. TagLoggingBucket (aws:executeScript)
3. CreateCloudTrailBucket (aws:executeScript)
4. TagCloudTrailBucket (aws:executeScript)
5. CreateCloudTrailBucketPolicy (aws:executeScript)
6. EnableCloudTrail (aws:executeScript)
7. TagCloudTrail (aws:executeScript)
8. Remediation (aws:executeScript)
