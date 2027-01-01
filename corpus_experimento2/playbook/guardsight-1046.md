---
documento: Defense Evasion - Subvert Trust Controls
fuente: playbook
tecnicas: T1553
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1046%20-%20Defense%20Evasion%20-%20Subvert%20Trust%20Controls.md
licencia: MIT
---

# Defense Evasion - Subvert Trust Controls

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Confirm that servers and workstations are logging to a central location
5.  Review firewall, IDS, and IPS rules routinely and update based on the needs of the environment
6.  Restrict access to critical assets as needed
7.  Conduct employee security awareness training
8.  Restrict users to the least privileges required
9.  Use application control and/or script blocking to block unapproved applications [1]
10.  Ensure "Hide Microsoft Entries" and "Hide Windows Entries" are both deselected in Autoruns [2]
11.  Utilize Windows Group Policy to manage root certificates [2]

## Identification
1.  Monitor for:
    a. Abnormal attempts to modify extended file attributes with utilities such as “xattr” [2]
    b. Deviations in expected Autoruns activity [2]
    c. Unexpected certificates installed on a system [3]
    d. Deviations in registered SIPs and trust providers [2]
    e. Outliers in signing certificate metadata [2]
2.  Investigate and clear ALL alerts associated with the impacted assets
3.  Routinely check firewall, IDS, IPS, and SIEM logs for any unusual activity

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Issue perimeter enforcement for known threat actor locations
5.  Archive scanning related artifacts such as IP addresses, user agents, and requests
6.  Determine the source and pathway of the attack
7.  Contain any DLL loaded by processes that are not supposed to be loaded by that process

## Eradication
1.  Close the attack vector by applying the Preparation steps listed above
2.  Perform endpoint/AV scans on targeted systems
3.  Reset any compromised passwords
4.  Inspect ALL assets and user activity for IOC consistent with the attack profile
5.  Inspect backups for IOC consistent with the attack profile PRIOR to system recovery
6.  Patch asset vulnerabilities

## Recovery
1.  Restore to the RPO within the RTO
2.  Address any collateral damage by assessing exposed technologies
3.  Resolve any related security incidents
4.  Restore affected systems to their last clean backup

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
3.  Implement policy changes to reduce future risk
4.  Utilize newly obtained threat signatures
5.  Remember that data and events should not be viewed in isolation but as part of a chain of behavior that could lead to other activities
