---
documento: Suspicious Sign-In: Ask the User, Then Their Manager
fuente: playbook
tecnicas: T1078, T1556
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/suspicious-signin/user-verification-containment.playbook.json
licencia: MIT
---

# Suspicious Sign-In: Ask the User, Then Their Manager

Asks the person whose account signed in whether they recognise it, escalates to their manager from the directory when nobody answers, and branches on the signed answer. 'No, that wasn't me' and 'nobody answered' both reach containment behind an analyst approval; 'yes, that was me' closes the case. Never asked on a confirmed true positive, and auto-sent only for alert classes the tenant opted into.

## Trigger

Severity: medium, high. Tags: suspicious-signin, impossible-travel, new-device.

## Inputs

- user: The account the suspicious sign-in was for
- source_ip: Where the sign-in came from, quoted back to the person being asked

## Steps

1. Ask the account holder (action: verify_user). Message: AiSOC saw a sign-in to your account from {{alert.source_ip}}. Was this you?
   On failure: abort
2. Approve containment (action: approval)
   Condition: verification_outcome != 'acknowledged'
   On failure: abort
3. Disable the account (action: disable_user)
   Condition: verification_outcome != 'acknowledged'
   On failure: abort
4. Revoke the account's sessions (action: revoke_session)
   Condition: verification_outcome != 'acknowledged'
   On failure: abort
5. Tell the SOC what the answer was (action: notify). Message: Verification for {{alert.user}} came back '{{verification_outcome}}' (asked: {{verification.stage}}). Containment {{verification_outcome}} != acknowledged.
6. Close the case when the user confirmed it was them (action: close_case)
   Condition: verification_outcome == 'acknowledged'
