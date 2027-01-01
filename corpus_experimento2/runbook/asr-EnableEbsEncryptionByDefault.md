---
documento: AWS remediation runbook: Enable Ebs Encryption By Default
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableEbsEncryptionByDefault.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Ebs Encryption By Default

## What does this document do?
This document enables EBS encryption by default for an AWS account in the current region using the EnableEbsEncryptionByDefault API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* ModifyAccount.EnableEbsEncryptionByDefaultResponse: JSON formatted response from the EnableEbsEncryptionByDefault API.

## Steps

1. ModifyAccount (aws:executeAwsApi): Enables EBS encryption by default for the account in the current region.
2. VerifyEbsEncryptionByDefault (aws:assertAwsResourceProperty): Checks if EbsEncryptionByDefault is enabled correctly from the previous step.
