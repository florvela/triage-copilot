---
documento: Anomalous Data Transfer: DLP / Exfiltration Response
fuente: playbook
tecnicas: T1041, T1048, T1567
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/anomalous-data/anomalous-data-transfer-response.playbook.json
licencia: MIT
---

# Anomalous Data Transfer: DLP / Exfiltration Response

Triggered by a DLP or UEBA alert detecting an anomalously large or out-of-policy data transfer, potential exfiltration to external destination, or sensitive data leaving the organization. Correlates evidence, blocks destination if malicious, and disables the user if compromise is confirmed.

## Trigger

Severity: high, critical. Tags: data-exfiltration, dlp-violation, anomalous-transfer, insider-threat, ueba.

## Inputs

- user: User responsible for the data transfer
- source_host: Internal host where the transfer originated
- destination_ip: External destination IP or domain
- data_volume_mb: Volume of data transferred in megabytes
- data_classification: Classification of the data (sensitive, confidential, pii, ip)
- transfer_protocol: Protocol used (https, ftp, sftp, email, usb, cloud)

## Steps

1. Enrich destination IP / domain (threat intel) (action: enrich)
2. Search SIEM for prior data transfer activity by user (action: search_siem)
3. Search SIEM for other users transferring to same destination (action: search_siem)
   Condition: inputs.destination_ip != null
4. Approval gate — block destination IP (action: approval). Message: Block destination IP '{{inputs.destination_ip}}' involved in anomalous data transfer ({{inputs.data_volume_mb}}MB, classification: {{inputs.data_classification}})?
   Condition: inputs.destination_ip != null
   On failure: abort
5. Block destination IP at perimeter (action: block_ip)
   Condition: steps.approval_block_dest.outcome == 'approved' && inputs.destination_ip != null
6. Approval gate — disable user account (action: approval). Message: Disable account for '{{inputs.user}}' due to suspected data exfiltration ({{inputs.data_volume_mb}}MB of {{inputs.data_classification}} data to {{inputs.destination_ip}})?
   On failure: abort
7. Disable user account (insider threat confirmed) (action: disable_user)
   Condition: steps.approval_disable_user.outcome == 'approved'
8. Revoke all active sessions for user (action: revoke_session)
   Condition: steps.approval_disable_user.outcome == 'approved'
9. Data exfiltration investigation (action: investigate)
10. Notify data security and CISO (action: notify). Message: Anomalous data transfer by {{inputs.user}}: {{inputs.data_volume_mb}}MB of {{inputs.data_classification}} data via {{inputs.transfer_protocol}} to {{inputs.destination_ip}}. Destination blocked: {{context.block_success}}.
11. Open data exfiltration ticket (action: create_ticket)
