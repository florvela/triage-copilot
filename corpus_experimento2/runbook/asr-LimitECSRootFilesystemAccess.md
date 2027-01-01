---
documento: AWS remediation runbook: Limit ECS Root Filesystem Access
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/LimitECSRootFilesystemAccess.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Limit ECS Root Filesystem Access

## Overview
This document limits root filesystem access to readonly for the ECS Task Definition.

## Pre-requisites
* None

## What does this document do?
Creates a new revision for the non-compliant task definition and sets root filesystem access to readonly.

## Input Parameters
* TaskDefinitionId: (Required) VPC to be remediated.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* LimitECSRootFilesystemAccess.Output

## Steps

1. LimitECSRootFilesystemAccess (aws:executeScript): Remediation Creates a new task definition revision with root filesystem access to readonly.
