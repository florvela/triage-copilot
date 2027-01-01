---
documento: BEC: Vendor Payment Redirect — Freeze
fuente: playbook
tecnicas: T1565.001
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/bec/bec-vendor-payment-redirect.playbook.json
licencia: MIT
---

# BEC: Vendor Payment Redirect — Freeze

Triggered when a vendor banking detail change happens via email. Freezes pending payments and pages CFO.

## Trigger

Severity: critical. Tags: bec.

## Steps

1. Freeze pending vendor payment (action: http)
2. Investigate vendor change (action: investigate)
3. Page CFO (action: notify). Message: Vendor payment {{alert.payment_id}} frozen pending review.
4. Wait for human approval (action: approval)
   On failure: abort
5. Release payment after approval (action: http)
6. Open BEC payment ticket (action: create_ticket)
