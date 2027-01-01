---
documento: DDoS: DNS Amplification
fuente: playbook
tecnicas: T1498.002
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ddos/ddos-amplification-dns.playbook.json
licencia: MIT
---

# DDoS: DNS Amplification

Triggered when an inbound spike of crafted DNS queries hits an authoritative server. Sinkholes spoofed sources.

## Trigger

Severity: high. Tags: ddos.

## Steps

1. Sinkhole spoofed sources (action: http)
2. Investigate amplification (action: investigate)
3. Notify network team (action: notify). Message: DNS amplification mitigated. {{context.sinkholed_count}} sources sinkholed.
4. Open DNS-amp ticket (action: create_ticket)
