---
documento: AWS remediation runbook: Create Log Metric Filter And Alarm
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/CreateLogMetricFilterAndAlarm.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Create Log Metric Filter And Alarm

## What does this document do?
Creates a CloudWatch metric filter and alarm for log monitoring by:
1. Creating an encrypted SNS topic for alarm notifications
2. Ensuring the specified log group exists (creates if missing)
3. Creating a metric filter on the log group with the specified pattern
4. Creating a CloudWatch alarm that triggers when the metric threshold is exceeded

This runbook is commonly used for security monitoring (e.g., failed login attempts,
unauthorized API calls, etc.) as required by various compliance standards.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* LogGroupName: (Required) Name of the CloudWatch log group to monitor
* FilterName: (Required) Name for the metric filter
* FilterPattern: (Required) Log filter pattern to match events
* MetricName: (Required) Name of the CloudWatch metric
* MetricNamespace: (Required) Namespace for the metric
* MetricValue: (Required) Value to record when pattern matches
* AlarmName: (Required) Name for the CloudWatch alarm
* AlarmDesc: (Required) Description for the alarm
* AlarmThreshold: (Required) Threshold value that triggers the alarm
* SNSTopicName: (Required) Name for the SNS topic for notifications
* KMSKeyArn: (Required) KMS key ARN for encrypting the SNS topic

## Security Standards / Controls
* CIS v1.2.0:     3.1-3.14

## Steps

1. CreateTopic (aws:executeScript)
2. TagTopic (aws:executeScript)
3. TagParameter (aws:executeScript)
4. CreateMetricFilerAndAlarm (aws:executeScript)
5. TagLogGroup (aws:executeScript)
6. TagAlarm (aws:executeScript)
