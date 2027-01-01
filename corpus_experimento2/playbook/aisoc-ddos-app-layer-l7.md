---
documento: DDoS: Application Layer L7
fuente: playbook
tecnicas: T1498.001
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ddos/ddos-app-layer-l7.playbook.json
licencia: MIT
---

# DDoS: Application Layer L7

Triggered by anomalous L7 request rate or pattern. Engages WAF rate-limit rule and challenge-page.

## Trigger

Severity: high, critical. Tags: ddos.

## Steps

1. Apply WAF rate-limit (action: http)
2. Enable challenge page (action: http)
3. Investigate L7 signature (action: investigate)
4. Notify SOC + platform (action: notify). Message: L7 DDoS on {{alert.target}}. WAF rate-limit + challenge on.
5. Open L7 DDoS ticket (action: create_ticket)
