---
documento: Credential Access - Password Spraying
fuente: playbook
tecnicas: T1110.003
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1017%20-%20Credential%20Access%20-%20Password%20Spraying.md
licencia: MIT
---

# Credential Access - Password Spraying

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure that workstations and servers are logging to a central location
4.  Verify that authentication attempts to systems and applications are being logged
5.  Set up network segmentation and firewalls to limit access to systems and services
6.  Make use of multi-factor authentication
7.  Establish and enforce a secure password policy

## Identification
1.  Monitor for:
    a. Failed login attempts for default and common account names
    b. Failed login attempts for the same account across multiple systems
    c. Failed login attempts to multiple systems from the same source
2.  Investigate and clear ALL alerts associated with the impacted assets

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Review logs to determine if the attacker successfully logged in to any accounts
5.  Lock any compromised accounts
6.  Issue perimeter enforcement for known threat actor locations

## Eradication
1.  Close the attack vector
2.  Reset the credentials of any compromised accounts
3.  Inspect any potentially compromised assets

## Recovery
1.  Restore to the RPO within the RTO
2.  Resolve any related security incidents
3.  Address collateral damage

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
