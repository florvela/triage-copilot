---
documento: AWS remediation runbook: Enforce HTTPS For ALB
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnforceHTTPSForALB.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enforce HTTPS For ALB

## Overview
This document adds HTTPS enforcement for an ALB.

## Pre-requisites
* The ALB must *not* have a listener on port 80 with a protocol other than HTTP.

## What does this document do?
Creates a new listener for HTTP on port 80 which redirects traffic to HTTPS on port 443. If a listener already exists for HTTP on port 80,
it will overwrite the default action to redirect to HTTPS on port 443.

## Input Parameters
* ResourceARN: (Required) ARN of the ALB.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* EnforceHTTPSForALB.Output

## Steps

1. EnforceHTTPSForALB (aws:executeScript): Remediation Configures a listener on port 80 to redirect HTTP traffic to HTTPS on port 443.
2. TagListener (aws:executeScript)
