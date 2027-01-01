---
documento: Revoke authentication credentials
fuente: runbook
origen: https://raw.githubusercontent.com/atc-project/atc-react/323c3274a9c801e72ef6a88e101e83be236028c2/docs/Response_Actions/RA_4601_revoke_authentication_credentials.md
licencia: Apache-2.0
---

# Revoke authentication credentials

Revoke authentication credentials. Stage: Eradication.

## Workflow

On this step, you supposed to know what kind of credentials have been compromised/you would like to revoke.
You need to revoke them in your Identity and Access Management system where they were created (i.e. Windows AD) using native functionality.

Warning:

- If the adversary has generated Golden Ticket in Windows Domain/forest, you have to revoke KRBTGT Account password **twice** for each domain in a forest and proceed to monitor malicious activity for next 20 minutes (Domain Controller KDC service doesn’t perform validate the user account until the TGT is older than 20 minutes old)
