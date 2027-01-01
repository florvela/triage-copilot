---
documento: AWS remediation runbook: Enable Encryption For SQS Queue
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableEncryptionForSQSQueue.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Encryption For SQS Queue

## What does this document do?
This document enables encryption on given Amazon Simple Queue Service (Amazon SQS) queue using
SetQueueAttributes API.

This document must only be used as a baseline to ensure that your Amazon SQS queues are encrypted with the minimum security best practice of using an AWS KMS customer managed CMK.
Based on your data policy, Amazon SQS queues should be encrypted with different customer managed CMKs as documented here.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* SQSQueueName: (Required)  The name of the Amazon SQS Queue.
* KmsKeyArn: (Required) The ARN of AWS KMS Key.

## Security Standards / Controls
* AWS FSBP v1.0.0:   SQS.1

## Steps

1. GetQueueUrl (aws:executeAwsApi)
2. EncryptSQSQueue (aws:executeAwsApi)
3. VerifyQueueEncryption (aws:waitForAwsResourceProperty)
