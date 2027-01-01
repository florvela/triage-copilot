---
documento: AWS remediation runbook: Configure Dynamo DB Auto Scaling
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/ConfigureDynamoDBAutoScaling.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Configure Dynamo DB Auto Scaling

## Overview
This document registers a DynamoDB table in provisioned mode with Application Auto Scaling and creates a new scaling policy based on the
parameters provided by the DynamoDB.1 control in Security Hub.

## Pre-requisites
* Configure the parameters for the DynamoDB.1 control in Security Hub.
* DynamoDB auto scaling requires the presence of a service linked role (AWSServiceRoleForApplicationAutoScaling_DynamoDBTable) that performs auto scaling actions on your behalf.

## What does this document do?
Registers the DynamoDB table with Application Auto Scaling; creates a new scaling policy with targetReadUtilization/targetWriteUtilization.
Since only the minProvisionedReadCapacity & minProvisionedWriteCapacity are provided in the finding data, the "max" counterpart is set to (2 * minProvisionedXXXXCapacity).

## Input Parameters
* TableId: (Required) VPC to be remediated.
* MinProvisionedReadCapacity: (Required) Minimum number of provisioned read capacity units for DynamoDB auto scaling.
* TargetReadUtilization: (Required) Target utilization percentage for read capacity.
* MinProvisionedWriteCapacity: (Required) Minimum number of provisioned write capacity units for DynamoDB auto scaling.
* TargetWriteUtilization: (Required) Target utilization percentage for write capacity.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* PutWriteScalingPolicy.Output
* PutReadScalingPolicy.Output

## Steps

1. CalculateMaxCapacity (aws:executeScript)
2. StringParamsToInt (aws:executeScript)
3. RegisterScalableTarget_WriteUnits (aws:executeAwsApi)
4. RegisterScalableTarget_ReadUnits (aws:executeAwsApi)
5. PutWriteScalingPolicy (aws:executeAwsApi)
6. PutReadScalingPolicy (aws:executeAwsApi)
