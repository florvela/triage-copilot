---
documento: AWS remediation runbook: Enable AWS Config
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAWSConfig.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable AWS Config

## What does this document do?
Enables AWS Config:
* Turns on recording for all resources.
* Creates an encrypted bucket for Config logging.
* Creates a logging bucket for access logs for the config bucket
* Creates an SNS topic for Config notifications
* Creates a service-linked role

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* KMSKeyArn: KMS Customer-managed key to use for encryption of Config log data and SNS Topic
* AWSServiceRoleForConfig: (Optional) The name of the exiting IAM role to use for the Config service. Default: aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig
* SNSTopicName: (Required) Name of the SNS Topic to use to post AWS Config messages.

## Output Parameters
* Remediation.Output: STDOUT and messages from the remediation steps.

## Steps

1. CreateTopic (aws:executeScript)
2. CreateAccessLoggingBucket (aws:executeAutomation)
3. CreateConfigBucket (aws:executeScript)
4. TagConfigBucket (aws:executeScript)
5. EnableConfig (aws:executeScript)
6. Remediation (aws:executeScript)
