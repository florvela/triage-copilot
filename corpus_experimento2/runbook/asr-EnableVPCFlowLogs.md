---
documento: AWS remediation runbook: Enable VPC Flow Logs
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableVPCFlowLogs.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable VPC Flow Logs

## What does this document do?
Enables VPC Flow Logs for a given VPC

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* VPC: VPC Id of the VPC for which logs are to be enabled
* RemediationRole: role arn of the role to use for logging
* KMSKeyArn: Amazon Resource Name (ARN) of the KMS Customer-Managed Key to use to encrypt the log group

## Security Standards / Controls
* AWS FSBP v1.0.0:   CloudTrail.2
* CIS v1.2.0:     2.7
* PCI:            CloudTrail.1

## Steps

1. Remediation (aws:executeScript)
2. TagIAMRole (aws:executeScript)
3. TagFlowLog (aws:executeScript)
