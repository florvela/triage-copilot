---
documento: AWS remediation runbook: Set Cloud Front Origin Domain
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/SetCloudFrontOriginDomain.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Set Cloud Front Origin Domain

## What does this document do?
This document updates the origin domain on a given CloudFront distribution to prevent a malicious third party from creating the referenced bucket and serving their own content through your distribution.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* DistributionId: (Required)  ID of the CloudFront Distribution to be updated.

## Security Standards / Controls
* NIST80053 v5.0.0:  CloudFront.12

## Steps

1. SetCloudFrontOriginDomain (aws:executeScript)
