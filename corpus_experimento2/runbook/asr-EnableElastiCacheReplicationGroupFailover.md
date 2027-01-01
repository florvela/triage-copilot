---
documento: AWS remediation runbook: Enable Elasti Cache Replication Group Failover
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/EnableElastiCacheReplicationGroupFailover.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Enable Elasti Cache Replication Group Failover

## Overview
This document enable automatic failover for an ElastiCache replication group.

## Pre-requisites
Replication group must have at least one read replica to enable autofailover.

## What does this document do?
Enables automatic failover for an ElastiCache replication group.

## Input Parameters
* GroupId: (Required) ID of the ElastiCache cluster.
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* EnableAutomaticFailover.Output

## Steps

1. EnableAutomaticFailover (aws:executeAwsApi)
