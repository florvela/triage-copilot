---
documento: AWS remediation runbook: Tag Dynamo DB Table Resource
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/TagDynamoDBTableResource.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Tag Dynamo DB Table Resource

## Overview
This document adds required tags to a non-compliant DynamoDB Table.

## Pre-requisites
* (Optional) Configure the tags you would like to add in the Security Hub settings for the DynamoDB.5 control.

## What does this document do?
Tags the given DynamoDB Table with the required tags specified in Security Hub. If no required tags are specified, adds a default tag to the resource.

## Input Parameters
* ResourceArn: (Required) DynamoDB Table to be tagged.
* RequiredTagKeys: (Optional) Security Control Parameters for DynamoDB.5.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* TagDynamoDBTableResource.Output

## Steps

1. TagDynamoDBTableResource (aws:executeScript): Remediation Adds required tags to a non-compliant DynamoDB Table.
