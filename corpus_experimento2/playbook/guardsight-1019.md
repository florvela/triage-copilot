---
documento: Persistence - BITS Jobs
fuente: playbook
tecnicas: T1197
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1019%20-%20Persistence%20-%20BITS%20Jobs.md
licencia: MIT
---

# Persistence - BITS Jobs

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure Antivirus/Endpoint Protection software is installed on systems
4.  Ensure that servers and workstations are logging to a central location
5.  Log network traffic

## Identification
1.  Monitor for:
    a. Unusual DNS activity
    b. Antivirus/Endpoint alerts
    c. IDS alerts
    d. The creation of new BITS jobs
2.  Investigate and clear ALL alerts associated with the impacted assets

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Issue perimeter enforcement for known threat actor locations
5.  Review the suspicious BITS job
6.  Lock any potentially compromised accounts
7.  Systems believed to have malware on them should be removed from the network

## Eradication
1.  Close the attack vector
2.  Patch asset vulnerabilities
3.  Perform Endpoint/AV scans on affected systems
4.  Review logs to determine if any other systems are affected
5.  Check for and remove other persistence mechanisms in place

## Recovery
1.  Restore to the RPO within the RTO
2.  Address collateral damage
3.  Determine how the BITS job was created
4.  Resolve any related security incidents

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
