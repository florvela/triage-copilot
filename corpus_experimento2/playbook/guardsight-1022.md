---
documento: Defense Evasion - Process Injection
fuente: playbook
tecnicas: T1055
origen: https://raw.githubusercontent.com/guardsight/gsvsoc_cirt-playbook-battle-cards/782d2d546ac2be77f6c452ebce5e5ffe25d88339/Markdown/GSPBC-1022%20-%20Defense%20Evasion%20-%20Process%20Injection.md
licencia: MIT
---

# Defense Evasion - Process Injection

## Preparation
1.  Patch asset vulnerabilities
2.  Perform routine inspections of controls/weapons
3.  Ensure antivirus/endpoint protection software is installed on workstations and laptops
4.  Secure local administrator accounts
5.  Ensure that servers and workstations are logging to a central location
6.  Configure endpoint security solutions to detect and block process injection behaviors
7.  On Unix-based operating systems, restrict the use of ptrace to privileged users
8.  Utilize Yama or other Linux security modules to configure advanced access control and process restrictions

## Identification
1.  Monitor for:
    a. CreateRemoteThread
    b. SuspendThread
    c. SetThreadContext
    d. ResumeThread
    e. QueueUserAPC
    f. NtQueueApcThread
    g. VirtualAllocEx
    h. WriteProcessMemory
2.  On Linux systems, monitor the ptrace system call
3.  Detect named pipe creation and connection events
4.  Collect DLL/PE file events
5.  Analyze process behavior and compare to expected activity
6.  Investigate and clear ALL alerts associated with the impacted assets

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
5.  Review the logs of all impacted assets
6.  Patch asset vulnerabilities

## Recovery
1.  Restore to the RPO within the RTO
2.  Address collateral damage
3.  Determine the root cause of the incident
4.  Resolve any related security incidents
5.  Restore affected systems to their last clean backup

## Lessons/Opportunities
1.  Perform routine cyber hygiene due diligence
2.  Engage external cybersecurity-as-a-service providers and response professionals
3.  Implement policy changes to reduce future risk
4.  Conduct employee security awareness training
