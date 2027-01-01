---
documento: AWS remediation runbook: Enable Cloud Trail Log File Validation
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCloudTrailLogFileValidation.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Cloud Trail Log File Validation

## What does this document do?
This runbook enables log file validation for your AWS CloudTrail trail using the UpdateTrail API.

## Input Parameters
* AutomationAssumeRole: (Required) The Amazon Resource Name (ARN) of the AWS Identity and Access Management (IAM) role that allows Systems Manager Automation to perform the actions on your behalf.
* TrailName: (Required) The name or Amazon Resource Name (ARN) of the trail you want to enable log file validation for.

## Output Parameters
* UpdateTrail.Output: The response of the UpdateTrail API call.

## Note: this is a local copy of the AWS-owned document to enable support in aws-cn and aws-us-gov partitions.

## Steps

1. UpdateTrail (aws:executeAwsApi): Enables log file validation for the AWS CloudTrail trail you specify in the TrailName parameter.
2. VerifyTrail (aws:assertAwsResourceProperty): Verifies log file validation is enabled for your trail.
