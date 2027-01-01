---
documento: Put compromised accounts on monitoring
fuente: runbook
origen: https://raw.githubusercontent.com/atc-project/atc-react/323c3274a9c801e72ef6a88e101e83be236028c2/docs/Response_Actions/RA_2003_put_compromised_accounts_on_monitoring.md
licencia: Apache-2.0
---

# Put compromised accounts on monitoring

Put (potentially) compromised accounts on monitoring. Stage: Identification.

## Workflow

Start monitoring for authentification attempts and all potentially harmful actions from (potentially) compromised accounts.
Look for anomalies, unusual network connections, unusual geolocation/time of work, actions that were never executed before.
Keep in touch with the real users and, in case of need, ask them if they executing some suspicious actions by themselves or not.
