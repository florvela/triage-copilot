---
documento: Initial Access - Trusted Relationship - Vendor Access to Infrastructure
fuente: playbook
tecnicas: T1199
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1006%20-%20Initial%20Access%20-%20Trusted%20Relationship%20-%20Vendor%20Access%20to%20Infrastructure.md
licencia: MIT
---

# Initial Access - Trusted Relationship - Vendor Access to Infrastructure

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Maintain a list of vendors with system or network access
4.  Verify that vendors only have access to necessary systems and networks
5.  Isolate vendor accessible systems from the rest of the network as much as possible
6.  Routinely audit vendor network access and system accounts
7.  Force vendor accounts to use multifactor authentication where possible
8.  Ensure all systems and network devices log to a central location

## Identification
1.  Monitor for:
    a. Vendor access during unusual hours/days
    b. Vendor access from unusual sources (i.e. geographic locations, IPs, etc.)
    c. Attempts by vendor accounts to access other systems/networks
2.  Investigate and clear ALL alerts associated with the impacted assets
3.  Routinely review vendor activity

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Issue perimeter enforcement for known threat actor locations
5.  Block access from the compromised vendor
6.  Lock accounts associated with the compromised vendor
7.  Inform vendor of detected activity
8.  Inspect all potentially compromised systems for IOCs

## Eradication
1.  Patch asset vulnerabilities
2.  Perform Endpoint/AV scans on the systems of affected users
3.  Review logs to determine extent of unauthorized activity

## Recovery
1.  Restore to the RPO within the RTO for affected systems
2.  Address collateral damage
3.  Reset passwords for vendors accounts
4.  Restore necessary vendor access when safe

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
