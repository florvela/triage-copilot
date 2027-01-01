---
documento: AWS remediation runbook: Configure SNS Topic For Stack
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/ConfigureSNSTopicForStack.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Configure SNS Topic For Stack

## What does this document do?
This document creates an SNS topic if it does not already exist, then updates the stack to notify the topic on changes

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* StackArn: (Required)  The ARN of the stack.

## Security Standards / Controls
* AWS FSBP v1.0.0:   CloudFormation.1

## Steps

1. ConfigureSNSTopic (aws:executeScript)
2. TagTopic (aws:executeScript)
