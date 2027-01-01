---
documento: AWS remediation runbook: Replace Code Build Clear Text Credentials
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/ReplaceCodeBuildClearTextCredentials.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Replace Code Build Clear Text Credentials

## What does this document do?
This document is used to replace environment variables containing clear text credentials in a CodeBuild project with Amazon EC2 Systems Manager Parameters.

## Input Parameters
* ProjectName: (Required) Name of the CodeBuild project (not the ARN).
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* ReplaceCredentials.ParameterNames - names of the Systems Manager parameters holding the credentials
* ReplaceCredentials.Policy - result of the API call to create an IAM policy for the project to access the new parameters
* ReplaceCredentials.AttachResponse - result of the API call to attach the new IAM policy to the project service role
* ReplaceCredentials.TaggingResult - result of tagging the new Systems Manager parameters

## Steps

1. ReplaceCredentials (aws:executeScript): Reads the build project, copies any clear text credential into a SecureString SSM parameter, grants the project service role access to those parameters, and updates the project environment to read them from Parameter Store.
2. TagPolicy (aws:executeScript): This step tags the IAM policy with the solution identifier
