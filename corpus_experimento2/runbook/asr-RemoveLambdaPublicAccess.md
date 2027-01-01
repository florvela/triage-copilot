---
documento: AWS remediation runbook: Remove Lambda Public Access
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RemoveLambdaPublicAccess.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Remove Lambda Public Access

## What does this document do?
This document removes the public resource policy. A public resource policy
contains a principal "*" or AWS: "*", which allows public access to the
function. The remediation is to remove the SID of the public policy.

## Input Parameters
* FunctionName: name of the AWS Lambda function that has open access policies
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.

## Output Parameters

* RemoveLambdaPublicAccess.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: Lambda.1
* CIS v1.2.0:      n/a
* PCI:             Lambda.1

## Steps

1. RemoveLambdaPublicAccess (aws:executeScript)
