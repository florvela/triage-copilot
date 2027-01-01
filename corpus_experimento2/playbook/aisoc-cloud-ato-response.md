---
documento: Cloud ATO: Compromised Cloud Account Response
fuente: playbook
tecnicas: T1078.004, T1535
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/cloud-account-takeover/cloud-ato-response.playbook.json
licencia: MIT
---

# Cloud ATO: Compromised Cloud Account Response

Triggered by anomalous API activity, impossible travel, or cloud CSPM alert indicating a compromised cloud account. Revokes active sessions, rotates credentials, preserves audit trail, and notifies cloud security team.

## Trigger

Severity: high, critical. Tags: cloud-account-takeover, cloud-ato, impossible-travel.

## Inputs

- cloud_user: Cloud account identity (IAM user, service account, or federated identity)
- cloud_provider: Cloud provider: aws | gcp | azure
- source_ip: Anomalous source IP from cloud trail
- access_key_id: AWS access key ID (if applicable)

## Steps

1. Enrich source IP reputation (action: enrich)
2. Search cloud audit trail for recent actions (action: search_siem)
3. Approval gate — revoke cloud sessions and keys (action: approval). Message: Revoke all active sessions and access keys for cloud user '{{inputs.cloud_user}}' ({{inputs.cloud_provider}})?
   On failure: abort
4. Revoke all active cloud sessions (action: revoke_session)
   Condition: steps.approval_revoke.outcome == 'approved'
   On failure: abort
5. Disable / deactivate access keys (action: http)
   Condition: steps.approval_revoke.outcome == 'approved'
6. Block anomalous source IP (if present) (action: block_ip)
   Condition: inputs.source_ip != null
7. Cloud ATO investigation (action: investigate)
8. Page cloud security team (SEV1) (action: notify). Message: Cloud ATO: {{inputs.cloud_user}} on {{inputs.cloud_provider}}. Sessions revoked: {{context.revoke_success}}. Source IP blocked: {{inputs.source_ip}}.
9. Open cloud ATO ticket (action: create_ticket)
