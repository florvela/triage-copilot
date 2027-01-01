---
documento: AWS remediation runbook: Enable Macie
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableMacie.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Macie

## What does this document do?
This document enables AWS Macie.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* EnableMacie.Output: The standard HTTP response from the EnableMacie API.

## Steps

1. EnableMacie (aws:executeAwsApi): Enables AWS Macie with publishing frequency set to the maximum allowed (six hours).
