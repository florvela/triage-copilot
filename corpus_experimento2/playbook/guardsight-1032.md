---
documento: Resource Development - Compromise Accounts
fuente: playbook
tecnicas: T1586, T1586.001, T1586.002
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1032%20-%20Resource%20Development%20-%20Compromise%20Accounts.md
licencia: MIT
---

# Resource Development - Compromise Accounts

## Preparation
1.  Patch asset vulnerabilities
2.  Enforce strong password policies
    a. Don’t allow the usage of old passwords
    b. Cycle passwords according to the organization’s best practices
    c. Enforce alpha-numeric passwords, with symbols, and longer than 8 characters
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Confirm that servers and workstations are logging to a central location
5.  Review firewall, IDS, and IPS rules routinely and update based on the needs of the environment
6.  Restrict access to RDP, SSH, and similar protocols
7.  Conduct employee security awareness training
8.  Restrict users to the least privileges required

## Identification
1.  Monitor:
    a. Social media activity related to your organization [1]
    b. Suspicious emails and attachments coming into your organization [2]
2.  Routinely check firewall, IDS, IPS, and SIEM logs for any unusual behavior [3]
3.  Analyze web application metadata for suspicious user-agent strings and other artifacts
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
1.  Restore to the RPO within the RTO
2.  Address any collateral damage by assessing exposed technologies
3.  Resolve any related security incidents
4.  Restore affected systems to their last clean backup

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
3.  Implement policy changes to reduce future risk
4.  Utilize newly obtained threat signatures
