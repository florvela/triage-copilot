---
documento: Execution - User Execution
fuente: playbook
tecnicas: T1204.002
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1029%20-%20Execution%20-%20User%20Execution.md
licencia: MIT
---

# Execution - User Execution

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Utilize threat intelligence to make informed decisions about defensive priorities
5.  Conduct employee security awareness training
6.  Consider restricting web-based content [1] that could be malicious such as:a. Javascriptb. Downloads from untrusted websitesc. Browser extensions
7.  Use application control to whitelist approved applications [2]
8.  Reference CIRT Playbook Battle Card: GSPBC-1002 - Credential Access - Spearphishing - Phishing [3]
9.  Ensure that servers and workstations are logging to a central location

## Identification
1.  Monitor for:
    a. Abnormal network activity
    b. Unauthorized downloads
    c. Emails with suspicious attachments
    d. IDS/IPS alerts
    e. Antivirus alerts
    f. Unusual executable files with the following file types: .exe, .doc, .pdf, .xls, .rtf, .scr, .lnk, .pif, and .cpl. [4]
2.  Investigate and clear ALL alerts

## Containment
1.  Inventory (enumerate & assess)
2.  Detect | Deny | Disrupt | Degrade | Deceive | Destroy
3.  Observe -> Orient -> Decide -> Act
4.  Utilize EDR hunter/killer agents to terminate offending processes
5.  Remove the affected system from the network
6.  Determine the source and pathway of the attack
7.  Issue a perimeter enforcement for known threat actor locations

## Eradication
1.  Close the attack vector
2.  Create forensic backups of affected systems
3.  Perform endpoint/AV scans on affected systems
4.  Reset any compromised passwords
5.  Inspect ALL assets and user activity for IOC consistent with the attack profile
6.  Inspect backups for IOC consistent with the attack profile PRIOR to system recovery
7.  Patch asset vulnerabilities

## Recovery
1.  Restore to the RPO within the RTO
2.  Assess and Address collateral damage
3.  Resolve any related security incidents
4.  Restore affected systems to their last clean backup

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
3.  Implement policy changes to reduce future risk
4.  Utilize newly obtained threat signatures
