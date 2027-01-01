---
documento: AWS remediation runbook: Update Secret Rotation Period
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/UpdateSecretRotationPeriod.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Update Secret Rotation Period

## What does this document do?
This document rotates a secret and sets its rotation period to 90 days.
RotateSecret API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SecretARN: (Required)  The ARN of the Secrets Manager secret.

## Security Standards / Controls
* AFSBP v1.0.0:  SecretsManager.4

## Steps

1. UpdateSecretRotationPeriod (aws:executeScript)
