---
documento: AWS remediation runbook: Enable Delivery Status Logging For SNS Topic
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableDeliveryStatusLoggingForSNSTopic.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Delivery Status Logging For SNS Topic

## What does this document do?
This document enables delivery status logging on given Amazon Simple Notification Service (Amazon SNS) topic using
SetTopicAttributes API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* LoggingRole: (Required) The ARN of the IAM Role used to log successful and failed deliveries.
* SNSTopicArn: (Required)  The ARN of the Amazon SNS Topic.

## Security Standards / Controls
* AWS FSBP v1.0.0:   SNS.2

## Steps

1. EnableDeliveryStatusLogging (aws:executeScript)
