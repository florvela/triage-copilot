---
documento: AWS remediation runbook: Enable API Gateway Execution Logs
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAPIGatewayExecutionLogs.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable API Gateway Execution Logs

## What does this document do?
This document enables logging on the given API Gateway Stage.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* APIGatewayStageArnSuffix: (Required) The suffix of the API Gateway stage ARN.
* LoggingLevel: (Required) The log level which should be set in the Stage.

## Security Standards / Controls
* AFSBP: APIGateway.1

## Steps

1. EnableAPIGatewayExecutionLogs (aws:executeScript): Remediation Enable logging in the API Gateway Stage
