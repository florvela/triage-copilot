---
documento: AWS remediation runbook: Remove Code Build Privileged Mode
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RemoveCodeBuildPrivilegedMode.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Remove Code Build Privileged Mode

## What does this document do?
This document removes CodeBuild project privileged mode to remove a build project's Docker container access to all devices.

## Input Parameters
* ProjectName: (Required) Name of the CodeBuild project (not the ARN).
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Security Standards / Controls
* AWS FSBP v1.0.0:  CodeBuild.5
* NIST 800-53 Rev5: CodeBuild.5

## Output Parameters
* RemoveCodeBuildPrivilegedMode.Output

## Steps

1. RemoveCodeBuildPrivilegedMode (aws:executeScript)
