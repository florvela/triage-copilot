---
documento: Supply Chain: Vendor Breach Notification
fuente: playbook
tecnicas: T1199
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/supply-chain/supply-vendor-breach.playbook.json
licencia: MIT
---

# Supply Chain: Vendor Breach Notification

Triggered when a vendor publishes a breach advisory matching internal vendor inventory. Blocks vendor IPs, opens procurement review.

## Trigger

Severity: high, critical. Tags: supply-chain.

## Steps

1. Block vendor IP ranges (action: http)
2. Investigate vendor exposure (action: investigate)
3. Notify procurement + sec (action: notify). Message: Vendor {{alert.vendor}} breach. IPs blocked. Review contracts and integrations.
4. Open vendor-breach ticket (action: create_ticket)
