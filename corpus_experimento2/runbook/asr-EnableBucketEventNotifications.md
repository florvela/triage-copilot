---
documento: AWS remediation runbook: Enable Bucket Event Notifications
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableBucketEventNotifications.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Bucket Event Notifications

## What does this document do?
This document creates an SNS topic if it does not already exist, then configures notifications on an S3 bucket that posts event notifications to that topic.

## Input Parameters
* AccountId: (Required) Account ID of the account for the finding
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* BucketName: (Required) Name of bucket that event notifications will be triggered on.
* TopicName: (Required) The name of the SNS topic to create and configure for notifications.

## Security Standards / Controls
* AWS FSBP v1.0.0:   S3.11

## Steps

1. EnableBucketEventNotifications (aws:executeScript)
2. TagTopic (aws:executeScript)
