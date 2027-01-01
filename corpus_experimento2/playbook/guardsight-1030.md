---
documento: Reconnaissance - Active Scanning
fuente: playbook
tecnicas: T1595, T1595.001, T1595.002
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1030%20-%20Reconnaissance%20-%20Active%20Scanning.md
licencia: MIT
---

# Reconnaissance - Active Scanning

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Confirm that servers and workstations are logging to a central location
5.  Verify that firewall, SIEM, IDS, and IPS appliances and software are up-to-date
6.  Review firewall, IDS, and IPS rules routinely and update based on the needs of the environment
7.  Restrict access to RDP, SSH, and similar protocols
8.  Remove default banners from remote connection protocols
9.  Remove default headers from web application responses

## Identification
1.  Monitor for:
    a. Excessive requests on public facing assets, especially if coming from a single source [1]
    b. Abnormal requests for public facing applications and protocols [1]
2.  Routinely check firewall, IDS, IPS, and SIEM logs for any unusual behavior
3.  Analyze web application metadata for suspicious user-agent strings and other artifacts [2]
4.  Investigate and clear ALL alerts

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Archive scanning related artifacts such as IP addresses, user agents, and requests
5.  Determine the source and pathway of the attack
6.  Issue a perimeter enforcement for known threat actor locations

## Eradication
1.  Close the attack vector by applying the Preparation steps listed above
2.  Perform endpoint/AV scans on targeted systems
3.  Reset any compromised passwords
4.  Inspect ALL assets and user activity for IOC consistent with the attack profile
5.  Inspect backups for IOC consistent with the attack profile PRIOR to system recovery
6.  Patch asset vulnerabilities

## Recovery
1.  Address any collateral damage by assessing exposed technologies
2.  Resolve any related security incidents

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
3.  Implement policy changes to reduce future risk
4.  Utilize newly obtained threat signatures
