---
documento: AWS remediation runbook: Tag Guard Duty Resource
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/TagGuardDutyResource.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Tag Guard Duty Resource

## Overview
This document adds required tags to a non-compliant GuardDuty resource.

## Pre-requisites
* None

## What does this document do?
Tags the given GuardDuty resource with the required tags specified in Security Hub. If no required tags are specified, adds a default tag to the resource.

## Input Parameters
* ResourceArn: (Required) GuardDuty resource to be tagged.
* RequiredTagKeys: (Optional) Security Control Parameters for GuardDuty.2.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* TagGuardDutyResource.Output

## Steps

1. TagGuardDutyResource (aws:executeScript): Remediation Adds required tags to a non-compliant GuardDuty resource.
