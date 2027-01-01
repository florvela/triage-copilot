---
documento: Persistence - Hijack Execution Flow
fuente: playbook
tecnicas: T1574
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1031%20-%20Persistence%20-%20Hijack%20Execution%20Flow.md
licencia: MIT
---

# Persistence - Hijack Execution Flow

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Conduct employee security awareness training
5.  Ensure all software is kept up to date
6.  Restrict the loading of remote DLLs [1]
7.  Restrict users to the least privileges required
8.  Confirm that servers and workstations are logging to a central location

## Identification
1.  Monitor for:
    a. Moving, renaming, replacing, or modifying of DLLs
    b. Applications loading DLLs not consistent with past behavior
    c. DLLs that have the same file name but abnormal paths
    d. Changes to environment variables
    e. Unusual process activity
    f. Suspicious modification or creation of .manifest and .local redirection files [2]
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
1.  Close the attack vector by applying the Preparation steps listed above
2.  Perform endpoint/AV scans on affected systems
3.  Reset any compromised passwords
4.  Inspect ALL assets and user activity for IOC consistent with the attack profile
5.  Inspect backups for IOC consistent with the attack profile PRIOR to system recovery
6.  Patch asset vulnerabilities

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
