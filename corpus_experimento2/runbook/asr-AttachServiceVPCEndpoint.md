---
documento: AWS remediation runbook: Attach Service VPC Endpoint
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/AttachServiceVPCEndpoint.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Attach Service VPC Endpoint

## Overview
This document creates and attaches a service interface endpoint to the VPC.

## Pre-requisites
* None

## What does this document do?
Creates and attaches service interface endpoint to VPC; by default, all subnets in the VPC are given access to the endpoint.

## Input Parameters
* ResourceArn: (Required) VPC to be remediated.
* ServiceName: (Required) Name of the AWS Service for which an endpoint should be created (e.g. 'ec2').
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* AttachServiceVPCEndpoint.Output

## Steps

1. AttachServiceVPCEndpoint (aws:executeScript): Remediation Creates and attaches service interface endpoint to VPC.
