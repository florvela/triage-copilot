---
documento: Network Containment: Segment Isolation Response
fuente: playbook
tecnicas: T1599
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/network-containment/network-containment-response.playbook.json
licencia: MIT
---

# Network Containment: Segment Isolation Response

Triggered by an alert requiring network-level containment of a host or subnet. Coordinates firewall/security-group rule changes to block lateral movement while preserving forensics and management access.

## Trigger

Severity: high, critical. Tags: network-containment, lateral-movement, c2, ransomware.

## Inputs

- host_or_subnet: Host IP or CIDR subnet to contain
- threat_type: Threat driving the containment (ransomware, c2, lateral-movement)
- allow_mgmt_ips: Management IPs to keep allowed during containment

## Steps

1. Enrich host reputation and asset context (action: enrich)
2. Search SIEM for outbound connections from host (action: search_siem)
3. Approval gate — apply network containment (action: approval). Message: Apply network containment for '{{inputs.host_or_subnet}}'? This will block all east-west traffic except management access.
   On failure: abort
4. Block inbound traffic to host via security group (action: block_ip)
   Condition: steps.approval_contain.outcome == 'approved'
5. Block outbound traffic from host via security group (action: block_ip)
   Condition: steps.approval_contain.outcome == 'approved'
6. Collect network flow evidence before isolation completes (action: run_script)
7. Network containment investigation (action: investigate)
8. Notify network and SOC teams (action: notify). Message: Network containment applied for {{inputs.host_or_subnet}} (threat: {{inputs.threat_type}}). Inbound blocked: {{context.block_inbound_success}}. Outbound blocked: {{context.block_outbound_success}}.
9. Open network containment ticket (action: create_ticket)
