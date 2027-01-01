---
documento: ATO: MFA Fatigue — Challenge & Reset
fuente: playbook
tecnicas: T1621
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/account-takeover/ato-mfa-fatigue-response.playbook.json
licencia: MIT
---

# ATO: MFA Fatigue — Challenge & Reset

Triggered when a user receives an unusual burst of MFA prompts. Enforces step-up auth and resets MFA factors after approval.

## Trigger

Severity: medium, high. Tags: account-takeover.

## Steps

1. Enrich user device posture (action: enrich)
2. Score MFA-fatigue likelihood (action: investigate)
3. Force step-up auth challenge (action: http)
4. DM user on Slack (action: notify). Message: We've challenged your sign-in due to repeated MFA prompts. Approve only if you initiated.
5. Wait for human approval (action: approval)
   On failure: abort
6. Reset enrolled MFA factors (action: http)
7. Open MFA-fatigue case (action: create_ticket)
