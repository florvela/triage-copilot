---
documento: AWS remediation runbook: Enable Athena Work Group Logging
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableAthenaWorkGroupLogging.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Athena Work Group Logging

## Overview
This document enables logging in the given Athena WorkGroup.

## Pre-requisites
* None

## What does this document do?
This document enables CloudWatch logging for the given Athena Work Group.

## Input Parameters
* WorkGroupName: (Required) Athena Work Group to be remediated.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* EnableWorkGroupLogging.Output

## Steps

1. EnableWorkGroupLogging (aws:executeAwsApi): Remediation Creates and attaches service interface endpoint to VPC.
