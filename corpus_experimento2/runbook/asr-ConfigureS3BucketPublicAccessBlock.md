---
documento: AWS remediation runbook: Configure S3 Bucket Public Access Block
fuente: runbook
origen: https://raw.githubusercontent.com/aws-solutions/automated-security-response-on-aws/fa5a3d70216e24c28f61081e1b4428e004ab2b9c/source/remediation_runbooks/ConfigureS3BucketPublicAccessBlock.yaml
licencia: Apache-2.0
---

# AWS remediation runbook: Configure S3 Bucket Public Access Block

## What does this document do?
This document is used to create or modify the PublicAccessBlock configuration for an Amazon S3 bucket.

## Input Parameters
* BucketName: (Required) Name of the S3 bucket (not the ARN).
* RestrictPublicBuckets: (Optional) Specifies whether Amazon S3 should restrict public bucket policies for this bucket. Setting this element to TRUE restricts access to this bucket to only AWS services and authorized users within this account if the bucket has a public policy.
* Default: "true"
* BlockPublicAcls: (Optional) Specifies whether Amazon S3 should block public access control lists (ACLs) for this bucket and objects in this bucket.
* Default: "true"
* IgnorePublicAcls: (Optional) Specifies whether Amazon S3 should ignore public ACLs for this bucket and objects in this bucket. Setting this element to TRUE causes Amazon S3 to ignore all public ACLs on this bucket and objects in this bucket.
* Default: "true"
* BlockPublicPolicy: (Optional) Specifies whether Amazon S3 should block public bucket policies for this bucket. Setting this element to TRUE causes Amazon S3 to reject calls to PUT Bucket policy if the specified bucket policy allows public access.
* Default: "true"
* AutomationAssumeRole: (Required) The ARN of the role that allows Automation to perform the actions on your behalf.

## Output Parameters
* ConfigureS3PublicAccessBlock.Output - JSON formatted response from the ConfigureS3PublicAccessBlock script.

## Note: this is a local copy of the AWS-owned document to enable support in aws-cn and aws-us-gov partitions.

## Steps

1. ConfigureS3BucketPublicAccessBlock (aws:executeScript): ConfigureS3PublicAccessBlock Configures the S3 bucket PublicAccessBlock.
