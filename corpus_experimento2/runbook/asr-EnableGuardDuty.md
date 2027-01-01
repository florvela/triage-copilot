---
documento: AWS remediation runbook: Enable Guard Duty
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableGuardDuty.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Guard Duty

## What does this document do?
This document enables Amazon GuardDuty.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Security Standards / Controls
* AFSBP v1.0.0:  GuardDuty.1

## Steps

1. EnableGuardDuty (aws:executeScript)
2. TagResource (aws:executeScript)
