---
documento: AWS remediation runbook: Enable Auto Secret Rotation
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAutoSecretRotation.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Auto Secret Rotation

## What does this document do?
This document enables automatic rotation on a Secrets Manager secret if a Lambda function is already associated with it.
RotateSecret API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SecretARN: (Required)  The ARN of the Secrets Manager secret.
* MaximumAllowedRotationFrequency: (Optional) The number of days that a secret must be automatically rotated within.

## Security Standards / Controls
* AFSBP v1.0.0:  SecretsManager.1

## Steps

1. EnableAutoSecretRotation (aws:executeScript)
