---
documento: Extract observables from email message
fuente: runbook
origen: https://raw.githubusercontent.com/atc-project/atc-react/323c3274a9c801e72ef6a88e101e83be236028c2/docs/Response_Actions/RA_2205_extract_observables_from_email_message.md
licencia: Apache-2.0
---

# Extract observables from email message

Extract observables from an email message. Stage: Identification.

## Workflow

Extract the data for further response steps:

- attachments (using munpack tool: `munpack email.eml`)
- from, to, cc
- subject of the email
- received servers path
- list of URLs from the text content of the mail body and attachments

This Response Action could be automated with TheHive EmlParser.
