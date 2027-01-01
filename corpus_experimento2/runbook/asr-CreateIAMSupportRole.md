---
documento: AWS remediation runbook: Create IAM Support Role
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/CreateIAMSupportRole.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Create IAM Support Role

## What does this document do?
This document creates a role to allow AWS Support access.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* CreateIAMRole.Output

## Steps

1. CreateIAMSupportRole (aws:executeScript): This step creates an IAM role to allow AWS Support access
2. TagRole (aws:executeScript): This step tags the IAM role with the solution identifier
