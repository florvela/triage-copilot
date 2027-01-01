---
documento: Remediating a compromised EC2 instance
fuente: runbook
origen: https://raw.githubusercontent.com/awsdocs/amazon-guardduty-user-guide/3156450fda50c0931799a497b0c90127b768cc2f/doc_source/guardduty_remediate.md
licencia: CC-BY-SA-4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
---

## Remediating a compromised EC2 instance

Follow these recommended steps to remediate a compromised EC2 instance in your AWS environment:

1. Investigate the potentially compromised instance for malware and remove any discovered malware. You can also refer to the AWS Marketplace for partner products that might help to identify and remove malware.

1. If you are unable to identify and stop unauthorized activity on your EC2 instance, we recommend that you terminate the compromised EC2 instance and replace it with a new instance as needed. The following are additional resources for securing your EC2 instances:
   + "Security and Network" section in Best practices for amazon EC2.
   + Amazon EC2 security groups for Linux instances and Amazon EC2 security groups for Windows instances.
   + Tips for securing your EC2 instances (Linux).
   + AWS security best practices
   + Infrastructure Domain Incidents on AWS

1. Browse for further assistance on the AWS developer forums: https://forums.aws.amazon.com/index.jspa

1. If you are a Premium Support package subscriber, you can submit a technical support request.
