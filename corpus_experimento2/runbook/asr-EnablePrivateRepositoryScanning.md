---
documento: AWS remediation runbook: Enable Private Repository Scanning
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnablePrivateRepositoryScanning.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Private Repository Scanning

## What does this document do?
This document enables image scanning configuration on a private ECR repository.
PutImageScanningConfiguration API.

## Input Parameters
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.
* RepositoryName: (Required) The name of the ECR private repository.

## Security Standards / Controls
* AFSBP v1.0.0:  ECR.1

## Steps

1. EnablePrivateRepositoryScanning (aws:executeScript)
