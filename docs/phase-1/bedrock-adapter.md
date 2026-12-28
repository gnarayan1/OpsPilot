# Phase 1.2a - Bedrock-compatible adapter (offline)

## Purpose

Phase 1.1 established a provider-independent runtime, a deterministic mock model and read-only synthetic tools. Phase 1.2a adds a model adapter using the Bedrock Converse request and response shapes, plus estimated token-cost reservation and reconciliation. The transport is still a local fixture, not a real language model or proof of model quality. The CLI cannot instantiate an AWS client and cloud_enabled remains false.

## Architecture: how the files work together

```mermaid
flowchart TD
    CLI[__main__.py selects bedrock-fixture] --> H[AgentHarness.run in runtime.py]
    H --> D[BedrockDecisionAdapter.decide]
    D --> P[Build request: task, observations, tool schemas]
    P --> C[Count input tokens using fixture]
    C --> B[Ledger.reserve maximum estimated cost]
    B -->|Denied| X[End run: limit exceeded]
    B -->|Allowed| F[FixtureConverseClient.converse]
    F --> R[Ledger.reconcile reported usage]
    R --> V[Parse response into ToolCall or Finish]
    V --> H
    H -->|ToolCall| A[IncidentTools.authorize and invoke]
    A -->|Observation| H
    H -->|Finish| Z[Return diagnosis and recommendation]
```

| File | Responsibility |
|---|---|
| `opspilot/__main__.py` | Composition root: builds the selected model, ledger, tools and harness. |
| `opspilot/contracts.py` | Provider-neutral ToolCall, Observation, Finish and ModelAdapter contract. Unchanged. |
| `opspilot/runtime.py` | Orchestrates decisions and tool execution; catches budget errors, emits usage, retains authority over tools. |
| `opspilot/bedrock_model.py` | Builds typed Converse requests, counts/reserves tokens before inference, reconciles usage, validates decisions. |
| `opspilot/bedrock_fixture.py` | Pretends to be the Bedrock client; reuses the deterministic mock's decision logic and emits fake token counts. |
| `opspilot/cost_ledger.py` | Decimal-based per-run budget ledger; the earlier platform/cost_governance/ledger.py now re-exports the same implementation. |
| `opspilot/simulator.py` | Authorizes and executes only synthetic read-only tools. Unchanged. |
| `tests/test_bedrock_model.py` | Exercises the normal path, malformed responses, budget and input limits, timeouts and denied tool requests. |

## Walk through a single iteration in VS Code

1. Open the OpsPilot folder and select **OpsPilot: Debug Bedrock fixture** in Run and Debug (Ctrl+Shift+D). Set a breakpoint in `BedrockDecisionAdapter.decide`, then F5. The 120-second runtime limit includes debugger pauses. For a local-only learning session you may temporarily increase it, restoring the original value before committing.
2. Step into `build_request`. `modelId` is `fixture-only`. The system prompt defines the investigation; the user message is JSON containing the task and observations collected so far. The tool configuration advertises four read-only tools with a service argument and a fifth pseudo-tool `finish_investigation` with diagnosis and recommendation fields. This last tool is parsed into Finish and is never executed in the simulator.
3. Inspect `inferenceConfig`: the default output limit is 1000 tokens. The adapter also enforces an 8000-token input cap. On this first iteration observations are empty.
4. Step into `count_tokens`. The fixture computes a synthetic count from request size; it is not a real tokenizer. A future supported live model can use the Bedrock CountTokens API with the same system, messages, and toolConfig fields.
5. Inspect `counted`, `reservation`, `ledger.spent`, and `ledger.reserved`. The ledger computes (input tokens x input rate + maximum output tokens x output rate) / 1,000,000, and reserves that much before sending an inference request. If it cannot reserve, BudgetExceeded stops the run. No Converse invocation occurs.
6. Step into `FixtureConverseClient.converse`. It decodes the request and runs the old MockIncidentModel to choose the next missing tool. It wraps the decision in an assistant message containing a toolUse block, plus fake inputTokens, outputTokens and stopReason. There is no inference or network activity.
7. Return to `decide`. Reconcile pricing using reported token usage before parsing the decision: an invalid response may still have incurred a provider charge in a future live system. The reservation is released and modeled spend increases. Validate exactly one tool request and the expected response shape.
8. Return to `AgentHarness.run`. It receives the same ToolCall contract used in Phase 1.1. Only after the runtime and tool independently authorize it does the tool execute. The resulting Observation is appended to the harness's evidence list and passed back into the next decision.
9. On the final decision, finish_investigation is parsed as Finish with approval_required=True regardless of model preferences. It is a recommendation, not an approval workflow or rollback execution.

### Why stateless prompts?

Each request resends the task and structured observations. This avoids hidden adapter conversation state and makes the first prototype easy to inspect and replay. The cost is growing prompt size and loss of native conversation context. A future stateful implementation can preserve real assistant toolUse messages and correlated toolResult blocks. We do not fabricate past assistant messages or capture private model reasoning. Tool schemas and prompt instructions are not an authorization boundary; the runtime and simulator enforce permissions separately.

## Cost controls and failure semantics

- Per-run estimated budget: $0.10 (config/project.json).
- Input cap: 8000 tokens per decision; output cap: 1000 by default.
- Model-call and tool-call limits remain independent of the cost cap.
- `Ledger.reserve` checks spent + reserved + proposed estimate against the limit; `reconcile` replaces the reservation with cost calculated from reported tokens.
- A timeout or missing usage retains the unresolved reservation and blocks further calls on the same adapter. No automatic retry. This avoids falsely assuming a failed response means free inference. In an actual system the reservation would need durable persistence and billing reconciliation.
- Reported usage exceeding the preflight bounds stops the run. Invalid response shapes are rejected after usage reconciliation if usage is available.
- The model-call counter counts attempts to obtain decisions; a pre-call denial may increment it without submitting inference. Trace model_usage events are cumulative snapshots; do not sum them.
- The CLI creates a fresh adapter and ledger per run. Daily/monthly controls, concurrency, durable reservations and other AWS services are not accounted for. Account-level budgets are not a guaranteed hard cap.

## Exercises and verified results

```powershell
python -m unittest discover -s tests -v
python -m opspilot --model bedrock-fixture --trace
python -m opspilot --trace
```

Baseline: 5 decisions, 4 read-only tool calls, 5015 fake input tokens, 400 fake output tokens, $0.007015 simulated expense (illustrative prices of $1/$5 per million input/output tokens), no outstanding reservation and zero AWS cost. These are not real model rates or actual token counts. The original mock still reports zero inference cost. 23 tests passed under system Python 3.15.1; the project Python 3.13 venv could not be launched by this assistant shell because of a Windows access restriction. Run again in your own VS Code session.

Practice: debug `test_pre_call_budget_blocks_inference` and observe client.calls=0. Debug `test_timeout_holds_reservation_and_blocks_more_calls` and inspect unresolved reservations. Debug `test_harness_denies_unauthorized_proposal` and distinguish a model proposal from authorization. Explain why the fifth decision is not a fifth tool call.

## Gate before live inference

Verify the sandbox SSO identity, AI budget blocking scope, consolidated account alerts, effective sandbox SCP and MFA. Select a low-cost on-demand model that supports Converse tool use and CountTokens, verify prices and regional access, and ensure any cross-region routing complies with SCPs. Introduce a separately gated SDK transport with explicit opspilot profile, least-privilege credentials, finite connect/read timeouts and SDK total_max_attempts=1. Use SDK stubs before real inference. Require owner approval for a bounded paid smoke test; no always-on infrastructure. Do not change cloud_enabled or use the illustrative rates for a real cost estimate. No live transport has been wired into this milestone.

References: [Converse API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html), [CountTokens API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_CountTokens.html), [CountTokens overview](https://docs.aws.amazon.com/bedrock/latest/userguide/count-tokens.html).
