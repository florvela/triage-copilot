---
documento: AWS remediation runbook: Enable Cloud Front Default Root Object
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableCloudFrontDefaultRootObject.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Cloud Front Default Root Object

## What does this document do?
This runbook configures the default root object for the Amazon CloudFront distribution you specify using the UpdateDistribution API.

## Input Parameters
* CloudFrontDistribution: (Required) The ARN of the CloudFront distribution you want to configure the default root object for.
* DefaultRootObject: (Required) The object that you want CloudFront to return when a viewer request points to your root URL.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* UpdateDistributionAndVerify.Output: The standard HTTP response from the UpdateDistribution API.

## Steps

1. UpdateDistributionAndVerify (aws:executeScript): Configures the default root object for the CloudFront distribution you specify in the CloudFrontDistributionId parameter and verifies it's successful modification. outputs * Output: The standard HTTP response from the UpdateDistribution API.
