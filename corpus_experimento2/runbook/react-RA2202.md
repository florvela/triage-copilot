---
documento: Collect email message
fuente: runbook
origen: https://raw.githubusercontent.com/atc-project/atc-react/323c3274a9c801e72ef6a88e101e83be236028c2/docs/Response_Actions/RA_2202_collect_email_message.md
licencia: Apache-2.0
---

# Collect email message

Collect an email message. Stage: Identification.

## Workflow

Collect an email message using the most appropriate option:

- Email Team/Email server: if there is such option
- The person that reported the attack (if it wasn't detected automatically or reported by victims)
- Victims: if they reported the attack
- Following the local computer forensic evidence collection procedure, if the situation requires it

Ask for the email in `.EML` format. Instructions:

  1. Drug and drop email from Email client to Desktop
  2. Archive with password "infected" and send to IR specialists by email
