---
documento: AWS remediation runbook: Disable TGW Auto Accept Shared Attachments
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/DisableTGWAutoAcceptSharedAttachments.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Disable TGW Auto Accept Shared Attachments

## What does this document do?
This document turns off AutoAcceptSharedAttachments on a transit gateway to ensure that only authorized VPC attachment requests are accepted.
ModifyTransitGateway API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* TransitGatewayId: (Required)  The Id of the transit gateway.

## Security Standards / Controls
* AFSBP v1.0.0:  EC2.23

## Steps

1. DisableTGWAutoAcceptSharedAttachments (aws:executeScript)
