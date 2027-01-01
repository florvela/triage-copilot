---
documento: AWS remediation runbook: Revoke Unauthorized Inbound Rules
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RevokeUnauthorizedInboundRules.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Revoke Unauthorized Inbound Rules

## What does this document do?
This document revokes inbound security group rules that allow unrestricted access to ports that are not authorized.
Authorized ports are listed in authorizedTcpPorts and authorizedUdpPorts parameters.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SecurityGroupId: (Required)  The ID of the Seurity Group.
* AuthorizedTcpPorts: (Optional) List of TCP ports authorized to be open to 0.0.0.0/0 or ::/0.
* AuthorizedUdpPorts: (Optional) List of UDP ports authorized to be open to 0.0.0.0/0 or ::/0.

## Security Standards / Controls
* AFSBP v1.0.0:  EC2.18

## Steps

1. RevokeUnauthorizedInboundRules (aws:executeScript)
