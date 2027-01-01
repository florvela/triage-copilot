---
documento: AWS remediation runbook: Enable Auto Scaling Group ELB Health Check
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAutoScalingGroupELBHealthCheck.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Auto Scaling Group ELB Health Check

## What does this document do?
This runbook enables health checks for the Amazon EC2 Auto Scaling (Auto Scaling) group you specify using the UpdateAutoScalingGroup API.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* AutoScalingGroupARN: (Required) The Amazon Resource Name (ARN) of the auto scaling group that you want to enable health checks on.
* HealthCheckGracePeriod: (Optional) The amount of time, in seconds, that Auto Scaling waits before checking the health status of an Amazon Elastic Compute Cloud (Amazon EC2) instance that has come into service.

## Output Parameters

* Remediation.Output - stdout messages from the remediation

## Security Standards / Controls
* AWS FSBP v1.0.0: Autoscaling.1
* CIS v1.2.0:   2.1
* PCI:          Autoscaling.1

## Steps

1. EnableELBHealthCheck (aws:executeAwsApi): Enable ELB health check type on ASG
2. Remediation (aws:executeScript)
