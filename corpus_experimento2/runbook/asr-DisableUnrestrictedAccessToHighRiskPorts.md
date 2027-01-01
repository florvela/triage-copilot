---
documento: AWS remediation runbook: Disable Unrestricted Access To High Risk Ports
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/DisableUnrestrictedAccessToHighRiskPorts.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Disable Unrestricted Access To High Risk Ports

## What does this document do?
This document disables unrestricted access to high risk ports using
DescribeSecurityGroupRules API,
ModifySecurityGroupRules API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SecurityGroupId: (Required)  The Id of the security group.

## Security Standards / Controls
* AFSBP v1.0.0:  EC2.19

## Steps

1. DisableUnrestrictedAccessToHighRiskPorts (aws:executeScript)
