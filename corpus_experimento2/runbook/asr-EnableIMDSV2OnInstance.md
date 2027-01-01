---
documento: AWS remediation runbook: Enable IMDSV2 On Instance
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableIMDSV2OnInstance.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable IMDSV2 On Instance

## What does this document do?
This document enables IMDS V2 by using the
ModifyInstanceMetadataOptions API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* InstanceARN: (Required)  The ARN of the Amazon EC2 Instance.

## Security Standards / Controls
* AWS FSBP v1.0.0:  EC2.8
* NIST 800-53 Rev5: EC2.8

## Steps

1. EnableIMDSV2OnInstance (aws:executeScript)
