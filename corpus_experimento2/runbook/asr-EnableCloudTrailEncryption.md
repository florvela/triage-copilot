---
documento: AWS remediation runbook: Enable Cloud Trail Encryption
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCloudTrailEncryption.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Cloud Trail Encryption

## What does this document do?
Enables encryption on a CloudTrail using the provided KMS CMK

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* KMSKeyArn (from SSM): Arn of the KMS key to be used to encrypt data
* TrailRegion: region of the CloudTrail to encrypt
* TrailArn: ARN of the CloudTrail to encrypt

## Security Standards / Controls
* AWS FSBP v1.0.0:   CloudTrail.2
* CIS v1.2.0:     2.7
* PCI:            CloudTrail.1

## Steps

1. Remediation (aws:executeScript)
