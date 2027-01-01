---
documento: AWS remediation runbook: Enable CFN Termination Protection
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCFNTerminationProtection.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable CFN Termination Protection

## What does this document do?
This document enables termination protection for a CloudFormation stack.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* StackArn: (Required) The ARN of the CloudFormation stack.

## Output Parameters
* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: CloudFormation.3

AIGenerated: "true"

## Steps

1. EnableTerminationProtection (aws:executeAwsApi)
2. VerifyRemediation (aws:assertAwsResourceProperty)
