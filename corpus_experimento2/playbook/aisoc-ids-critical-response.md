---
documento: IDS/IPS Critical Alert: Network Intrusion Response
fuente: playbook
tecnicas: T1046, T1071, T1190
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ids-critical/ids-critical-response.playbook.json
licencia: MIT
---

# IDS/IPS Critical Alert: Network Intrusion Response

Triggered by an IDS/IPS signature at critical severity indicating active exploitation, C2 communication, or lateral movement detected at the network layer. Enriches source IP, blocks traffic, and escalates.

## Trigger

Severity: high, critical. Tags: ids, ips, network-intrusion, exploitation, c2, dga, c2-beacon.

## Inputs

- source_ip: External attacker or suspect source IP
- destination_ip: Internal host targeted by the IDS/IPS alert
- signature: IDS/IPS rule or signature name that fired
- protocol: Network protocol (TCP/UDP/etc)
- dest_port: Destination port

## Steps

1. Enrich source IP reputation (action: enrich)
2. Search SIEM for prior activity from source IP (action: search_siem)
3. Block source IP at perimeter (action: block_ip)
4. Approval gate — isolate targeted internal host (action: approval). Message: Isolate internal host '{{inputs.destination_ip}}' targeted by IDS/IPS critical alert (sig: {{inputs.signature}})?
   On failure: abort
5. Network-isolate targeted host (action: isolate_host)
   Condition: steps.approval_contain_dest.outcome == 'approved' && inputs.destination_ip != null
6. Create SIEM notable event for IDS critical (action: create_notable_event)
7. IDS/IPS critical investigation (action: investigate)
8. Notify SOC and network team (action: notify). Message: IDS Critical: {{inputs.signature}} from {{inputs.source_ip}} targeting {{inputs.destination_ip}}. Source IP blocked: {{context.block_success}}.
9. Open IDS critical ticket (action: create_ticket)
