---
documento: Container Escape: Runtime Breach Response
fuente: playbook
tecnicas: T1610, T1611
origen: https://raw.githubusercontent.com/beenuar/AiSOC/c059ccac9e49bb52266c6aa690b92db9e0710eb0/playbooks/packs/v1/container-escape/container-escape-response.playbook.json
licencia: MIT
---

# Container Escape: Runtime Breach Response

Triggered by container runtime security alert (Falco, Sysdig, or similar) indicating a container escape attempt or successful breakout to the host. Kills the offending container, isolates the node, and preserves evidence.

## Trigger

Severity: high, critical. Tags: container-escape, container-breakout, runtime-security.

## Inputs

- container_id: Container ID of the offending container
- node_host: Kubernetes node / host running the container
- namespace: Kubernetes namespace
- pod_name: Kubernetes pod name
- process_name: Suspicious process that triggered the alert

## Steps

1. Enrich container image and process (action: enrich)
2. Kill offending container (action: kill_process)
3. Cordon Kubernetes node (prevent new pod scheduling) (action: http)
4. Approval gate — isolate the Kubernetes node (action: approval). Message: Network-isolate node '{{inputs.node_host}}'? This will drain all pods and may impact running workloads.
   On failure: abort
5. Network-isolate compromised node (EDR) (action: isolate_host)
   Condition: steps.approval_isolate_node.outcome == 'approved'
   On failure: abort
6. Collect container forensic artifacts (action: run_script)
7. Container escape investigation (action: investigate)
8. Alert platform / DevSecOps team (action: notify). Message: Container escape on node {{inputs.node_host}} (pod: {{inputs.pod_name}}, ns: {{inputs.namespace}}). Container killed: {{context.kill_success}}. Node isolated: {{context.isolate_success}}.
9. Open container escape ticket (action: create_ticket)
