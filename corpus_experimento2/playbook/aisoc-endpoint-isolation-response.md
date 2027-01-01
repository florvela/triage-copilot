---
documento: Endpoint Isolation: EDR-Driven Host Quarantine
fuente: playbook
tecnicas: T1204, T1486
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/endpoint-isolation/endpoint-isolation-response.playbook.json
licencia: MIT
---

# Endpoint Isolation: EDR-Driven Host Quarantine

Triggered when an endpoint requires emergency isolation due to confirmed or high-confidence compromise (ransomware spread, active C2 communication, lateral movement staging). Uses EDR to network-isolate the host while preserving management connectivity, collects forensic artifacts, and notifies the SOC.

## Trigger

Severity: high, critical. Tags: endpoint-isolation, ransomware, c2-communication, lateral-movement, host-compromise.

## Inputs

- host: Hostname or IP of the endpoint to isolate
- compromise_type: Type of compromise driving isolation (ransomware, c2, lateral-movement, malware)
- user: User logged into the endpoint at time of alert
- ioc_hash: IOC hash associated with the compromise, if known
- parent_case_id: Parent case ID for grouping related incidents

## Steps

1. Enrich host asset context and existing alerts (action: enrich)
2. Enrich IOC hash (if available) (action: enrich)
3. Search SIEM for lateral movement indicators from this host (action: search_siem)
4. Collect forensic artifacts before isolation (action: run_script)
5. Approval gate — network-isolate endpoint (action: approval). Message: Network-isolate endpoint '{{inputs.host}}' (user: {{inputs.user}}) due to {{inputs.compromise_type}}? This will cut all network connectivity except EDR management channel.
   On failure: abort
6. Network-isolate host via EDR (action: isolate_host)
   Condition: steps.approval_isolate.outcome == 'approved'
   On failure: abort
7. Block IOC hash globally across fleet (action: block_ioc)
   Condition: inputs.ioc_hash != null
8. Run AV scan on isolated host (action: run_av_scan)
   Condition: steps.isolate_host.outcome == 'success'
9. Endpoint isolation investigation (action: investigate)
10. Notify SOC team and endpoint owner (action: notify). Message: Endpoint '{{inputs.host}}' isolated due to {{inputs.compromise_type}} (user: {{inputs.user}}). Forensics collected: {{context.forensics_success}}. IOC blocked: {{context.block_ioc_success}}.
11. Open endpoint isolation ticket (action: create_ticket)
