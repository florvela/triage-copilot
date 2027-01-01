---
documento: AWS remediation runbook: Tighten Resource Policy
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/TightenResourcePolicy.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Tighten Resource Policy

## What does this document do?
This document tightens resource policies by replacing wildcard principals (`Principal: "*"`)
with the owning account ID. If the account is a member of an AWS Organization, it also adds
an `aws:PrincipalOrgID` condition key to allow access from all accounts within the organization.

## Input Parameters
* ResourceArn: (Required) The ARN of the resource with the policy to modify.
* ResourceType: (Required) The type of resource (e.g., `s3`, `kms`).
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* TightenResourcePolicy.Output - JSON formatted response from the TightenResourcePolicy script.

## Steps

1. TightenResourcePolicy (aws:executeScript): Tightens the resource policy by replacing wildcard principals with the owning account ID and adding aws:PrincipalOrgID condition if the account is in an organization.
