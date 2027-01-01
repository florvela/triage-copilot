---
documento: AWS remediation runbook: Configure Auto Scaling Launch Config No Public IP
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/ConfigureAutoScalingLaunchConfigNoPublicIP.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Configure Auto Scaling Launch Config No Public IP

## What does this document do?
This document migrates the Auto Scaling group to a Launch Template that does not assign a public IP address.
Auto Scaling groups still backed by a Launch Configuration are migrated to a Launch Template as part of the remediation.
The original non-compliant launch configuration is deleted once no Auto Scaling group still references it.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* AutoScalingResourceId: (Required) The name of the Auto Scaling group or launch configuration from the finding.

## Output Parameters
* Remediation.Output - the per-Auto-Scaling-group remediation results

## Security Standards / Controls
* NIST 800-53 Rev5: Autoscaling.5

## Steps

1. ResolveTarget (aws:executeScript)
2. BuildLaunchTemplateData (aws:executeScript)
3. Remediation (aws:executeScript)
