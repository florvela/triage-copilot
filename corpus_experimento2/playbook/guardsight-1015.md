---
documento: Defense Evasion - Disabling Security Software
fuente: playbook
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1015%20-%20Defense%20Evasion%20-%20Disabling%20Security%20Software.md
licencia: MIT
---

# Defense Evasion - Disabling Security Software

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure Antivirus/Endpoint Protection software is installed on systems
4.  Ensure that servers are logging to a central location
5.  Verify that regular users don’t have excessive permissions

## Identification
1.  Monitor for:
    a. Unusual DNS activity
    b. Antivirus/Endpoint alerts
    c. IDS/IPS alerts
    d. An unusual absence of logs from security software
2.  Investigate and clear ALL alerts associated with the impacted assets

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Issue perimeter enforcement for known threat actor locations
5.  Temporarily remove the affected system from the network

## Eradication
1.  Close the attack vector
2.  Patch asset vulnerabilities
3.  Perform Endpoint/AV scans on affected users
4.  Review logs to determine if any other systems are affected

## Recovery
1.  Restore to the RPO within the RTO
2.  Address collateral damage
3.  Determine the root cause of the breach
4.  Resolve any related security incidents

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
