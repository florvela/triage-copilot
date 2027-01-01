---
documento: Phishing: Email Investigation & Remediation
fuente: playbook
tecnicas: T1566, T1566.001
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/phishing/phishing-investigation.playbook.json
licencia: MIT
---

# Phishing: Email Investigation & Remediation

Triggered by a phishing alert from an email gateway or a user report. Extracts IOCs, blocks the sender domain, and resets credentials that may have been compromised. The retraction step here still requires EMAIL_GATEWAY_URL, which no compose file or .env.example sets, so on a default deployment the message is NOT retracted and the step is skipped. Depth 7.1 added a real mailbox purge, and it is not this step: report the message to POST /phishing/reports and purge the campaign through POST /phishing/campaigns/{id}/purge, which dispatches purge_email once per recipient under the capability contract, verifies each mailbox and can be reversed. That path needs AISOC_FEATURE_MAILBOX_REMEDIATION and a Microsoft 365 or Google Workspace connector; it is not reachable as a playbook step because the engine has no purge_email step type.

## Trigger

Severity: high, critical. Tags: phishing, email-security.

## Inputs

- message_id: Email message ID from the alert
- sender_domain: Sender domain extracted from the From header
- recipient_user: Primary recipient user identity
- attachment_hash: SHA-256 of any malicious attachment

## Steps

1. Enrich sender domain reputation (action: enrich)
2. Enrich attachment hash (if present) (action: enrich)
3. Retract the message via the tenant's email gateway (needs EMAIL_GATEWAY_URL; no-op when unset — the real mailbox purge is POST /phishing/campaigns/{id}/purge, not this step) (action: http)
4. Approval gate — block sender domain (action: approval). Message: Block sender domain '{{inputs.sender_domain}}' at email gateway and DNS firewall?
   On failure: abort
5. Block sender domain (action: block_ip)
   Condition: steps.approval_block_domain.outcome == 'approved'
6. Check if recipient clicked link / opened attachment (action: http)
7. Approval gate — force password reset (if click detected) (action: approval). Message: Recipient '{{inputs.recipient_user}}' may have clicked link. Force password reset + MFA?
   Condition: context.click_detected == true
   On failure: abort
8. Force password reset for recipient (action: reset_password)
   Condition: steps.approval_reset.outcome == 'approved'
9. Phishing investigation (action: investigate)
10. Notify security team (action: notify). Message: Phishing alert: {{inputs.sender_domain}} → {{inputs.recipient_user}}. Message retracted: {{context.retract_success}}. Domain blocked: {{context.domain_blocked}}.
11. Open phishing ticket (action: create_ticket)
