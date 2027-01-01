---
documento: AWS remediation runbook: Set Log Group Retention Days
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/SetLogGroupRetentionDays.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Set Log Group Retention Days

## What does this document do?
This document Sets the CloudWatch Log Group Retention setting to the provided value.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* LogGroupArn: (Required)  The ARN of the Log Group.
* RetentionDays: (Optional) The number of days to retain the log events in the specified log group.

## Output Parameters
* SetLogGroupRetentionDays.Output

## Security Standards / Controls
* NIST 800-53 Rev5: CloudWatch.16

## Steps

1. GetLogGroupNameFromArn (aws:executeScript)
2. SetLogGroupRetentionDays (aws:executeAwsApi): Sets the retention days for a Log Group.
