---
documento: AWS remediation runbook: Revoke Unrotated Keys
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RevokeUnrotatedKeys.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Revoke Unrotated Keys

## What does this document do?
This document disables active keys that have not been rotated for more than 90 days. Note that this remediation is **DISRUPTIVE**. It will disabled keys that have been used within the previous 90 days by have not been rotated by using the UpdateAccessKey API. Please note, this automation document requires AWS Config to be enabled.

## Input Parameters
* IAMUserName: (Required) User Name for the non-compliant IAM User.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* MaxCredentialUsageAge: (Optional) Maximum number of days a key is allowed to be unrotated before revoking it. DEFAULT: 90

## Output Parameters
* RevokeUnrotatedKeys.Output

## Steps

1. RevokeUnrotatedKeys (aws:executeScript): This step deactivates IAM user access keys that have not been rotated in more than MaxCredentialUsageAge days
