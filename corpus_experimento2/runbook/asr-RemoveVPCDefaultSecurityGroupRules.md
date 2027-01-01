---
documento: AWS remediation runbook: Remove VPC Default Security Group Rules
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/RemoveVPCDefaultSecurityGroupRules.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Remove VPC Default Security Group Rules

## What does this document do?
This document removes all inbound and outbound rules from the default security group in an Amazon VPC. A default security group is defined as any security group whose name is `default`. If the security group ID passed to this automation document belongs to a non-default security group, this document does not perform any changes to the AWS account.

## Input Parameters
* GroupId: (Required) The unique ID of the security group.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* RemoveRulesAndVerify.Output - Success message or failure exception.

## Steps

1. CheckDefaultSecurityGroup (aws:assertAwsResourceProperty): Verifies that the security group name does match `default`. If the group name does match `default`, go to the next step: DescribeSecurityGroups.
2. RemoveRulesAndVerify (aws:executeScript): Removes all rules from the default security group.
