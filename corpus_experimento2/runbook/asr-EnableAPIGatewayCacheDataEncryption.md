---
documento: AWS remediation runbook: Enable API Gateway Cache Data Encryption
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAPIGatewayCacheDataEncryption.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable API Gateway Cache Data Encryption

## What does this document do?
This document enables encryption on API Gateway REST API cache data

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* APIGatewayStageName: (Required) The name of the API Gateway REST API stage.

## Security Standards / Controls
* NIST 800-53 Rev5: APIGateway.5

## Steps

1. EnableAPIGatewayCacheDataEncryption (aws:executeScript): Remediation Enable encryption on API Gateway REST API cache data
