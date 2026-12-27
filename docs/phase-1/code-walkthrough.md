# Phase 1.1 — Walk through the agent harness from start to finish

This guide explains the actual local code in OpsPilot, not a proposed cloud design. All actions here use synthetic data and a scripted model surrogate. No AWS services, model calls, tokens or model charges are involved.

## 1. The key mental model

Think of the harness as an execution coordinator. The model chooses the next action; the harness decides whether it can proceed; the tools return facts; the harness sends those facts back to the model. The loop ends when the model returns a final recommendation or a guardrail stops it.

```mermaid
sequenceDiagram
 participant CLI as __main__.py
 participant H as AgentHarness
 participant M as MockIncidentModel
 participant T as IncidentTools
 participant F as example.json
 CLI->>F: Load fixture via IncidentTools
 CLI->>H: run("order-service")
 loop Until Finish or limit/deny
  H->>M: decide(service, observations)
  M-->>H: ToolCall or Finish
  alt ToolCall
   H->>T: authorize(call)
   T-->>H: Allow or raise ToolDenied
   H->>T: invoke(call)
   T-->>H: evidence dictionary
   H->>H: append Observation, trace and counters
  else Finish
   H-->>CLI: RunResult
  end
 end
 CLI->>CLI: Print summary and optional JSONL trace
```

The simulator actually loads the fixture once at construction. Subsequent tool calls read the in-memory evidence. The model does not directly access the fixture, tool methods, IAM or network. The harness acts as the boundary.

## 2. Read the files in this order

| File | Responsibility | What it depends on |
|---|---|---|
| opspilot/__main__.py | Entry point; wire components together; print output | JSON config, simulator, mock model, runtime |
| opspilot/contracts.py | Shared types; model adapter protocol | Python standard library |
| opspilot/runtime.py | Run loop and orchestration, limits, events, policy checks | Contracts and simulator's tool interface |
| opspilot/mock_model.py | Scripted decisions from observations | Contracts |
| opspilot/simulator.py | Read-only tools, authorization and argument scope | Fixture and contracts |
| simulator/incidents/example.json | Synthetic evidence and evaluation label | None |
| config/project.json | Limits and cloud flag | None |
| tests/test_harness.py | Test normal and denied paths | Components above |

The file platform/cost_governance/ledger.py is a separate prototype with independent tests. It is not yet wired into this mock loop. AWS CDK files are also not part of this execution. They will be used to define deployed resources later.

## 3. Entry point: __main__.py

Run `python -m opspilot --trace` from the repository root. Python executes the package's __main__.py, which calls main(). The flag means "write a local trace."

It reads config/project.json, requires cloud_enabled=false, initializes IncidentTools with the synthetic fixture, creates MockIncidentModel and RunLimits, injects them into AgentHarness, and calls run(tools.service).

Equivalent wiring, separated for readability:

```python
tools = IncidentTools(root / "simulator/incidents/example.json")
model = MockIncidentModel()
limits = RunLimits(10, 15, 120)
harness = AgentHarness(model, tools, limits)
result = harness.run(tools.service)
```

The model and tools are injected instead of constructed inside the harness. This enables a different model adapter to be introduced later while preserving the execution loop.

## 4. Contracts: contracts.py

ToolCall is a proposal, not a completed action:

```python
ToolCall(name="query_metrics", arguments={"service": "order-service"})
```

Observation is the result of an executed tool:

```python
Observation(
    tool="query_metrics",
    data={"service": "order-service", "error_rate_percent": 18.4,
          "p95_latency_ms": 2800}
)
```

Finish is a terminal recommendation, not proof that remediation occurred:

```python
Finish(
    diagnosis="Possible payment configuration regression",
    recommendation="Recommend a simulated rollback after human approval; verify error rate and latency afterward.",
    approval_required=True
)
```

ModelAdapter is a Protocol, i.e. a structural Python interface:

```python
def decide(self, task: str, observations: tuple[Observation, ...]) -> ToolCall | Finish:
    ...
```

Any compatible adapter can implement this method. A real Bedrock adapter must translate these types to model requests/results and handle tool-call schemas, usage, errors, provider limits and message state. The current single-decision contract is a deliberate simplification; Bedrock can also return multiple tool requests, which we must handle explicitly later.

## 5. Simulator: simulator.py

IncidentTools loads example.json and checks synthetic=true. It stores only service, symptoms and evidence; the ground_truth field is deliberately not exposed. This keeps the known evaluation answer separate from the data the agent investigates.

The exposed tool behaviors:

| Name | Returns |
|---|---|
| query_metrics | Service, error_rate_percent and p95_latency_ms |
| query_logs | Synthetic timeout messages |
| deployment_history | Synthetic configuration-change events |
| retrieve_runbook | Static safe investigation steps and requirement for approval |

The policy allows only four tool names and the exact argument {"service": "order-service"}. The harness calls authorize before execution, and invoke checks again. This is independent of model decisions. A proposal to simulate_rollback, an unknown action, or a query for another service is rejected. There is no approval UI or write tool yet.

This is a local, intentionally simple authorization boundary, not actual AWS IAM or AgentCore Policy.

## 6. Runtime: runtime.py

RunLimits sets the maximum number of model decisions, tool invocations and cooperative elapsed time. AgentHarness.run creates a UUID run ID, starts a monotonic timer, and initializes empty lists of observations and trace events.

The core loop is conceptually:

```python
observations = []
while model_calls < max_model_calls:
    check_elapsed_time()
    model_calls += 1
    decision = model.decide(service, tuple(observations))
    if isinstance(decision, Finish):
        return completed_result(decision)
    check_tool_limit()
    tools.authorize(decision)
    tool_calls += 1
    data = tools.invoke(decision)
    observations.append(Observation(decision.name, data))
```

This simplified pseudocode omits the actual trace/error-handling code; see runtime.py for implementation.

Important: the model chooses *which* tool and arguments; the harness decides *whether* to execute. The harness owns counters, timeout checks, stop reasons and the accumulated observations. The model has no power to override limits merely by returning a proposal.

If authorization denies, a run ends blocked; if a resource limit is reached, limit_exceeded; if a model/tool exception occurs, error. There are no automatic retries. The time limit is cooperative between calls, not preemptive cancellation of a slow call.

## 7. A complete run, exactly what happens

Initial state: service=order-service, observations=[], model_calls=0, tool_calls=0.

| Iteration | Observations when decide runs | Model result | Tool result added by runtime |
|---:|---|---|---|
| 1 | None | ToolCall(query_metrics, service=order-service) | error rate 18.4%, P95 latency 2,800 ms |
| 2 | Metrics | ToolCall(query_logs, same service) | Connection timeout from synthetic payment-service |
| 3 | Metrics, logs | ToolCall(deployment_history, same service) | Synthetic payment configuration changed |
| 4 | Metrics, logs, deployments | ToolCall(retrieve_runbook, same service) | Correlate errors, propose rollback only with evidence, require approval, verify metrics |
| 5 | All four results | Finish with conditional diagnosis/recommendation | None; terminal run result |

MockIncidentModel rebuilds by_tool from observations each time. It returns the first missing tool name from the ordered list. On the fifth call, it sees all four results, checks whether error rate is above 5%, logs contain payment/timeout, and deployment evidence contains payment/configuration. If the conditions match, it emits the possible regression diagnosis. Otherwise it recommends continuing investigation. It is a deterministic test surrogate, not actual model reasoning.

The final counters are 5 model decisions and 4 tool calls. No fifth tool call is needed because Finish ends the loop. The estimated inference cost is hardcoded $0.00 for mock mode, not a measured AWS billing value. There is no real cloud remediation.

## 8. Trace and run state

Observations are the task context supplied to the model in each iteration. The trace is a separate audit record for developers and future evaluators. It has ordered event types:

- run_started
- tool_proposed
- authorization (allow/deny)
- tool_result
- decision_finished
- run_finished

For this successful run there are 15 events: one start, three events per four successful tool calls, one terminal decision, one finish. Each includes a run ID, sequence number, timestamp and schema version. Error/limit paths produce different events. With --trace, main writes one JSON object per line to artifacts/traces/, an ignored local folder. No hidden model reasoning is captured.

This trace is not a durable memory store. Later it may support safe replay, evaluations and learning after suitable data protection, versioning and retention.

## 9. Debug it in VS Code

1. Open opspilot/__main__.py and set a breakpoint on the AgentHarness construction or .run call.
2. In opspilot/runtime.py, set a breakpoint on decision = self.model.decide(service, tuple(observations)).
3. Run Python module opspilot with argument --trace using the debugger (choose the project virtual environment and workspace root).
4. Step into MockIncidentModel.decide. Watch by_tool, then step out and inspect decision.
5. Step into authorize and invoke; inspect data, observations, model_calls and tool_calls.
6. Continue to the breakpoint on the next iteration. The observations list grows in order. On iteration 5, decision is Finish.

A simple terminal walkthrough can also be run with `python -m opspilot --trace`. Inspect the generated relative trace path and open the JSONL file in VS Code.

## 10. What exists versus what we will add

| Capability | Today | Future |
|---|---|---|
| Model | Scripted mock | Bedrock Converse adapter |
| Tools | In-memory synthetic functions | MCP/AgentCore Gateway and Lambda |
| Permissions | Exact name/argument allowlist | Agent/user/task identities and independent Cedar/IAM enforcement |
| Safety | No write tools; read-only scope; run limits | Model/tool output checks, explicit action-bound approvals, isolation, safety evals |
| Trace | JSONL, in memory until CLI writes it | Durable, versioned/redacted traces and replay |
| Cost | Zero-cost mock and separate ledger tests | Token counts, pre-call reservations/reconciliation, shared budget, real cost attribution |
| State | One synchronous process | Checkpointing, retries with idempotency, durable runtime |
| Memory | Observations within a single run | Provenance-aware cross-run memory |
| Deployment | None | CDK and AgentCore experiments following verified budget/identity gates |

The important design choice is separating responsibility rather than prematurely using a managed framework that hides the control flow. As we replace the model and tools with AWS-backed adapters, we keep the runtime contract while making it more robust.

## 11. Check your understanding

- Why does the model return ToolCall instead of calling IncidentTools directly?
- Why does a successful investigation have five decisions but four tool calls?
- Where do previous tool results live between decisions?
- What would happen if a model proposed a tool for inventory-service?
- Why is ground_truth intentionally excluded from the model input?
- What must change when the mock is replaced with a paid model?

Answer key: The runtime authorizes and executes proposals; the last decision returns Finish; observations are held by the harness; wrong-service arguments are denied before invoke; excluding labels avoids leaking the answer; real model usage must be mapped into the contracts with validated tool calls, timeouts, usage accounting and pre-call budget checks.

### Windows VS Code debug configuration

The checked-in `.vscode/launch.json` provides **OpsPilot: Debug local agent**. It invokes the package as a module (`python -m opspilot --trace`), using the project `.venv/Scripts/python.exe` and workspace root. This avoids `ImportError: attempted relative import with no known parent package`, which occurs if `opspilot/__main__.py` is run as a standalone script.

Stop the current debugger (Shift+F5), select `.venv/Scripts/python.exe` with **Python: Select Interpreter**, open Run and Debug (Ctrl+Shift+D), choose **OpsPilot: Debug local agent**, and press F5. No manual terminal activation is needed for this launch configuration. Use `python -c "import sys; print(sys.executable)"` in an activated terminal to verify the interpreter. Breakpoints in runtime.py and mock_model.py work regardless of the active editor file.

Avoid **Python Debugger: Current File** for package entry points. The unrelated Maven output from CDK's node_modules does not diagnose this Python import error.
