---
documento: AWS remediation runbook: Revoke Unused IAM User Credentials
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RevokeUnusedIAMUserCredentials.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Revoke Unused IAM User Credentials

## What does this document do?
This document revokes unused IAM passwords and active access keys. This document will deactivate expired access keys by using the UpdateAccessKey API and delete expired login profiles by using the DeleteLoginProfile API. Please note, this automation document requires AWS Config to be enabled.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* IAMUserName: (Required) User Name for the non-compliant IAM User.
* MaxCredentialUsageAge: (Required) Maximum number of days within which a credential must be used. The default value is 90 days.

## Output Parameters
* RevokeUnusedIAMUserCredentials.Output - Success message or failure Exception.

## Steps

1. RevokeUnusedIAMUserCredentials (aws:executeScript): This step deactivates expired IAM User access keys and deletes expired login profiles
