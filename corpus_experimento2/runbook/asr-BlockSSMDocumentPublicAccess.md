---
documento: AWS remediation runbook: Block SSM Document Public Access
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/BlockSSMDocumentPublicAccess.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Block SSM Document Public Access

## What does this document do?
This document modifies SSM document permissions to prevent cross-account public access.

## Input Parameters
* DocumentArn: (Required) SSM Document name to be changed.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* BlockSSMDocumentPublicAccess.Output

## Steps

1. BlockSSMDocumentPublicAccess (aws:executeScript): Remediation Removes public access to the SSM Document
