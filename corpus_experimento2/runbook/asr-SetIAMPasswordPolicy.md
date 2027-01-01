---
documento: AWS remediation runbook: Set IAM Password Policy
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/SetIAMPasswordPolicy.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Set IAM Password Policy

## What does this document do?
This document sets the AWS Identity and Access Management (IAM) user password policy for the AWS account using the UpdateAccountPasswordPolicy API.

Every password policy setting is a required parameter. The ASR control runbook for IAM.7 supplies
all of them on every execution, using the baseline the Security Hub controls require, overridden by
any custom control parameters configured in Security Hub. Callers must state each value explicitly
rather than relying on a default that could silently apply a policy the controls still fail.

## Input Parameters
* AllowUsersToChangePassword: (Required) Allows all IAM users in your AWS account to use the AWS Management Console to change their own passwords.
* HardExpiry: (Required) Prevents IAM users from setting a new password after their password has expired.
* MaxPasswordAge: (Required) The number of days that an IAM user password is valid. Valid range is 1 to 1095.
* MinimumPasswordLength: (Required) The minimum number of characters allowed in an IAM user password. Valid range is 6 to 128.
* PasswordReusePrevention: (Required) Specifies the number of previous passwords that IAM users are prevented from reusing. Valid range is 1 to 24.
* RequireLowercaseCharacters: (Required) Specifies whether IAM user passwords must contain at least one lowercase character from the ISO basic Latin alphabet (a to z).
* RequireNumbers: (Required) Specifies whether IAM user passwords must contain at least one numeric character (0 to 9).
* RequireSymbols: (Required) Specifies whether IAM user passwords must contain at least one of the following non-alphanumeric characters :! @ \# $ % ^ * ( ) _ + - = [ ] { } | '.
* RequireUppercaseCharacters: (Required) Specifies whether IAM user passwords must contain at least one uppercase character from the ISO basic Latin alphabet (A to Z).
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
## Output Parameters
* UpdateIAMUserPasswordPolicy.Output

## Steps

1. UpdateIAMUserPasswordPolicy (aws:executeScript): Sets or updates the AWS account password policy using input parameters using UpdateAccountPasswordPolicy API. Verify AWS account password policy using GetAccountPasswordPolicy API.
