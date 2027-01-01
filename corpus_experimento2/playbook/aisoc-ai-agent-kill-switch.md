---
documento: AI Agent Kill Switch
fuente: playbook
tecnicas: T1078, T1552
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/ai-agent-kill-switch/ai-agent-kill-switch.playbook.json
licencia: MIT
---

# AI Agent Kill Switch

Stop one compromised AI agent: block its gateway key, deactivate the provider key behind it, kill the agent process on the host, and ask the model one bounded question about whether the account itself needs demoting. Every containment step is behind an approval, and the approval declares what happens if nobody answers. Distinct from services/actions kill_switch.py, which is the platform-wide autonomy stop and is not an agent control.

## Trigger

Severity: high, critical. Tags: ai-agent-compromise, provider-key-exposed, agent-anomaly.

## Inputs

- gateway_key: Virtual key the agent presents at the AI gateway
- provider_key_id: Provider API key id behind the agent
- agent_host: Host running the agent process
- agent_process: Agent process id or name
- principal: Person or service identity the agent acts for

## Steps

1. Read the gateway key's current state (action: search_siem)
2. Is this the agent's own scheduled work or somebody else driving it? (action: ask_model)
3. Approve stopping this agent (action: approval)
   On failure: abort
4. Block the agent's gateway key (action: block_ioc)
5. Kill the agent process on the host (action: kill_process)
6. Tell the agent's owner what was stopped and why (action: notify). Message: An AI agent acting for you was contained: its gateway key was blocked and its process stopped. The provider key behind it needs a separate decision.
