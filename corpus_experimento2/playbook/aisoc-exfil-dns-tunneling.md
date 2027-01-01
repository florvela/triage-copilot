---
documento: Exfil: DNS Tunneling
fuente: playbook
tecnicas: T1071.004
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/data-exfil/exfil-dns-tunneling.playbook.json
licencia: MIT
---

# Exfil: DNS Tunneling

Triggered by high-entropy DNS query length on a host. Sinkholes the suspect domain and isolates the host.

## Trigger

Severity: critical. Tags: data-exfil.

## Steps

1. Enrich domain reputation (action: enrich)
2. Sinkhole domain at resolver (action: http)
3. Isolate beaconing host (action: isolate_host)
   On failure: abort
4. Investigate DNS tunneling (action: investigate)
5. Page on-call (action: notify). Message: DNS tunneling {{alert.host}} -> {{alert.dns_query}} sinkholed and isolated.
6. Open DNS-tunnel ticket (action: create_ticket)
