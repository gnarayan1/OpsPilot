# Phase 1.1 — Local agent harness (mock model)

## Goal
Learn the agent execution loop without making any paid AWS requests. A deterministic mock stands in for an LLM; the platform owns the action boundary.

## Execution contract
Model adapter returns a typed ToolCall or Finish. Harness validates task scope, authorizes each tool proposal independently, enforces model/tool-call limits, records decisions and outcomes as structured events, and stops on errors rather than retrying. The simulator exposes only read tools, not the expected benchmark label. The scripted mock chooses four reads, checks evidence, and recommends simulated remediation with human approval; it never applies a remediation.

```mermaid
flowchart TD
 A[Input: order-service] --> B[Mock model adapter]
 B --> C{Finish or tool call?}
 C -->|Tool| D[Independent authorization and limits]
 D -->|Allow| E[Read synthetic evidence]
 D -->|Deny| F[Stop and audit]
 E --> B
 C -->|Finish| G[Recommendation and trace]
```

## Run locally
From project root using your Python virtual environment:
```powershell
python -m unittest discover -s tests -v
python -m opspilot --trace
```
Trace JSONL goes to ignored artifacts/traces/. It records sequence, run ID, UTC timestamp, proposed actions, policy outcomes, tool results, counters, and terminal outcome. Use only synthetic data and avoid secrets in logs. It does not capture hidden reasoning.

## Limitations
The mock is scripted, not an LLM, and cannot demonstrate model quality or prompt-injection robustness. Diagnosis is a hypothesis based on synthetic correlated evidence. No mutations/approval workflow yet. Runtime deadline is cooperative between synchronous calls, not a hard preemption mechanism. Daily/monthly budget reservation, token accounting, persistence, evaluation, Bedrock adapter and AgentCore are future milestones. No paid calls; $0 model cost.

## Next
Verify Phase 0 cloud controls; implement the Bedrock adapter with a bounded smoke test and explicit approval. Add an evaluation suite and replay, then MCP Gateway / Cedar independently.
