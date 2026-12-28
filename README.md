# OpsPilot — Secure, Cost-Governed Agent Platform on AWS

**Living project README | Started December 24, 2026 | Updated December 25, 2026**

OpsPilot is a personal, hands-on engineering lab for building the durable primitives of an enterprise agent platform. Its goals are to develop practical agent infrastructure skills for agentic AI engineering and platform leadership roles, and publish an evidence-based engineering journey.

This repository is the source of truth. It is a learning project using synthetic data, not a production or employer system.

## 1. Project charter

| Constraint | Decision |
|---|---|
| Owner | Geeth Narayanan |
| Development time | About 7 hours/week |
| Primary language | Python |
| Cloud | AWS, planned primary region us-east-1 |
| Account | Dedicated OpsPilot-Sandbox member account under existing AWS Organizations |
| Monthly spending target ceiling | $50 total AWS spend; not an enforceable hard cap |
| Routine project spending target | $20/month or less |
| Bedrock model inference budget | $15/month |
| Delivery | Incremental working demos, notes, architecture decisions, tests and real measurements |
| Public portfolio | GitHub and LinkedIn after review; no publication yet |

Success means developing reusable agent primitives, explaining their trade-offs and demonstrating measured behavior. Building a single chatbot is not the objective.

## 2. Use cases

### First customer: Incident Investigation Agent

A synthetic e-commerce system contains Order, Payment and Inventory services. The agent investigates service failures by querying simulated metrics, logs, deployments and runbooks. It proposes a diagnosis and remediation, with approval required for simulated operational modifications.

Example: the Order Service has increased errors and latency. Synthetic evidence points to a recent Payment Service configuration regression. The agent should identify the likely cause, recommend a rollback and obtain approval before changing simulator state.

No real production service, customer logs, employer data, or unrestricted remediation will be connected to this project.

### Second customer: FinOps Investigation Agent (planned)

Investigate synthetic cloud cost anomalies and recommend appropriate cost reductions using the same execution, identity, tool, budget and evaluation interfaces. A second agent will demonstrate that the platform is reusable rather than coupled to one use case.

## 3. Agent platform engineering capabilities

| Capability | OpsPilot learning goal |
|---|---|
| Runtime and harness | Bounded execution loop, checkpoints, recovery and idempotency |
| Tool use and MCP | Typed tool discovery, invocation contracts, validation and gateway enforcement |
| Identity and permissioning | Separate user, agent and runtime identities; least privilege and scoped authorization |
| Guardrails and safety | Treat tool outputs as untrusted; protect action boundaries and simulator writes |
| Cost governance | Reserve budget before paid calls, measure usage, reconcile and stop loops |
| Observability and replay | Structured run events, decision summaries, tool calls/results, versions and outcomes |
| Memory | Provenance-aware, validated lessons from incident outcomes |
| Evaluation and improvement | Ground-truth cases, safety regression tests, controlled promotion and rollback |
| Leadership judgment | Platform ownership, build/adopt/partner trade-offs and measurable outcomes |

Do not claim access to a model's private chain-of-thought. Capture observable decisions, tool actions, state changes, outcomes and any reasoning summaries explicitly returned by the provider.

## 4. Architecture strategy — hybrid, cost-first

Start with a local Python agent harness and Amazon Bedrock Converse API. Implement key contracts before using their managed equivalents so we can evaluate trade-offs. Later, adopt AWS AgentCore Gateway, Policy, Runtime, Memory and Evaluations selectively.

```mermaid
flowchart TD
  U[Local CLI / future dashboard] --> H[Bounded Python agent harness]
  H --> M[Bedrock on-demand model]
  H --> G[Authorized tool gateway / future AgentCore Gateway]
  G --> T[Simulator tools / future Lambda MCP tools]
  H --> C[Budget reservations and checkpoints]
  H --> L[Structured execution trace]
  T --> D[Synthetic logs, metrics, deployments and runbooks]
  L --> E[Offline evaluations and replay]
  E --> P[Reviewed improvements and rollout gates]
```

Planned AWS stack: Bedrock on-demand model (evaluate Nova Lite / alternative available models), Python, Lambda, DynamoDB on-demand, S3 and CloudWatch. Later experiments: AgentCore consumption-based microVM Runtime, Gateway, Identity, Cedar Policy, Memory and Evaluations. Local Streamlit dashboard when useful. CDK in Python only when deployment is approved.

No always-on compute, NAT Gateway, EKS, RDS, OpenSearch collection, provisioned model throughput, or public endpoint in the early phases. Prefer small fixtures and offline deterministic tests; avoid paying for evaluations until the existing baseline is measured.

## 5. What has been completed

### December 24 — Phase 0 kickoff and AWS spending safeguards

- Established the project charter, eight-week plan, and hybrid design.
- Created the local scaffold, configuration, synthetic incident fixture, local preflight and cost ledger tests.
- Confirmed the existing AWS account was an Organizations management account.
- Created **OpsPilot-Sandbox** as a dedicated AWS member account; console screenshot showed it listed.
- Enabled the SCP capability as part of the budget-blocking setup; user subsequently reported budget creation. We still need to verify the actual effective policies in the console.
- User reported creating the **$15/month AI budget** and the **$50/month consolidated cost budget**.
- Prepared the custom sandbox infrastructure denylist and user reported completing its creation/attachment. Local JSON syntax passed; AWS Access Analyzer validation and effective attachment have not been independently verified.
- Initial local preflight and four cost-ledger unit tests passed.
- Original default Python 3.15.1 was used because the installed Python 3.13 Windows Store executable was inaccessible from the assistant environment.

### December 25 — Secure identity and developer setup

- Root login replaced for development by an organization-wide IAM Identity Center setup (root remains for essential administration).
- User created a named Identity Center user and a one-hour AdministratorAccess permission set.
- Console screenshot confirmed assumed-role access in **OpsPilot-Sandbox**. Sandbox administration is for human setup only; agents will have separate least-privilege roles.
- Installed AWS CLI v2.44.8 (verified executable at Program Files\\Amazon\\AWSCLIV2\\aws.exe).
- Configured named SSO profile **opspilot** (verified it exists).
- Corrected an invalid SSO URL: use the AWS access portal URL ending in .awsapps.com/start, not the IAM account sign-in URL.
- Confirmed AWS-specific Codex skills are installed locally, including amazon-bedrock, aws-iam, aws-billing-and-cost-management, aws-cdk, aws-serverless, aws-observability, aws-security, aws-sdk-usage and aws-well-architected-review.
- Assistant STS check could not connect to the SSO credentials endpoint; user must run verification from their PowerShell before cloud work.

## 6. Spending and security safeguards

### AWS account structure

```text
Existing management account
  ├── Consolidated bill and $50 cost budget
  ├── IAM Identity Center (organization instance)
  ├── AWS Budgets service-linked role / SCP administration
  └── OpsPilot-Sandbox (member account)
        ├── $15 Bedrock AI budget (managed from management account)
        ├── OpsPilot-CostGuardrail draft SCP
        ├── Human SSO role (AdministratorAccess)
        └── Future dedicated least-privilege agent roles
```

The following are the agreed or reported controls; console verification is pending where indicated.

| Layer | Configuration | Evidence |
|---|---|---|
| Account wide | $50 monthly cost budget; actual alerts $5/$15/$25/$35/$45; forecast $50 if supported | Budget creation user-reported; exact alerts pending verification |
| Bedrock | $15 monthly AI cost budget; recommended alerts 20%, 50%, 75%, 100%; public on-demand metric | Budget creation user-reported; scope and blocking pending verification |
| Bedrock automatic block | Specific OpsPilot member; all models; no identity filter; Budgets manages SCP | Not independently verified |
| Provisioning guardrail | Deny unneeded EC2/NAT/EKS/RDS/OpenSearch/ALB/provisioned Bedrock actions in sandbox only | User-reported creation/attachment; validate and confirm effective policy |
| Project budget | Pause at $25 actual; $30 project stop target; $20 routine target | Planned; automatic project-wide stop not configured |
| Agent runtime | $1/day, $0.10/run, 20 runs/day, one concurrent run; max 10 LLM calls, 15 tool calls, 1,000 output tokens/call, 120 seconds, zero automatic retries | Configuration and local ledger only; runtime enforcement pending |

**AWS Budgets is not a guaranteed real-time spending cap.** AI budget blocking is limited to covered Bedrock requests and can lag; it does not stop AgentCore, storage, existing resources or other workloads. SCPs limit permissions but do not stop already-running resources or all routes to generating charges. Budget safeguards and application limits are complementary. Billing is consolidated in the management account.

No paid model requests or application deployments have been made by the assistant so far. Actual bill has not been independently measured.

See [budget guardrails](docs/phase-0/aws-budget-guardrails.md) and [sandbox SCP](infrastructure/policies/sandbox-cost-guardrail.scp.json). Keep FullAWSAccess attached; never attach the custom denylist at the organization root. **Policy was NOT AWS Access Analyzer validated — manual review required; existing user-reported attachment should be checked.**

## 7. Current status and next session

- [x] Local project scaffold and documentation
- [x] Dedicated AWS member account created (observed)
- [x] AI and overall cost budgets created (user-reported)
- [x] Custom SCP created/attached (user-reported)
- [x] IAM Identity Center sandbox access (observed)
- [x] CLI installed and named profile exists (verified locally)
- [ ] Verify root and Identity Center MFA status
- [x] Verify CLI caller is the intended sandbox account and an assumed role (owner confirmed)
- [ ] Verify $15 budget applies to sandbox only and blocking is enabled
- [ ] Verify $50 consolidated budget, threshold amounts and email notifications
- [ ] Verify sandbox guardrail attachment, AWS policy validation and existing account spend
- [ ] Confirm a safe model/region and authorize exactly one bounded paid smoke test
- [ ] Phase 1: build the agent harness with synthetic fixture and structured traces

### Resume from this point

From a new PowerShell window:

```powershell
# Open PowerShell in the OpsPilot repository root
aws --version
aws sts get-caller-identity --profile opspilot
python scripts/preflight.py
python -m unittest discover -s tests -v
```

Compare the returned account ID with the sandbox member ID in AWS Organizations; confirm the ARN is an assumed role. Do not publish the account ID or full ARN. If the SSO session has expired, use `aws sso login --profile opspilot`. If the CLI is missing from the assistant's PATH, the installed executable was verified at `C:\Program Files\Amazon\AWSCLIV2\aws.exe`.

Use the explicit named profile on every AWS call; do not configure default or root credentials. The preflight is local-only and checks that cloud deployment remains disabled.

## 8. Implementation roadmap

| Phase | Scope | Deliverable |
|---|---|---|
| 0 | AWS safety, identity and local setup | Verified spending and access gates |
| 1 / Week 1 | Agent loop, fixture, tool calling | Local investigation using Bedrock, trace and budget |
| 2 / Week 2 | Gateway, IAM, MCP and policy | Independent allow/deny/approval controls |
| 3 / Week 3 | Runtime, lifecycle and recovery | AgentCore comparison; bounded sessions |
| 4 / Week 4 | Memory, state and replay | Repeatable, sanitized trajectories and vetted lessons |
| 5 / Week 5 | Evaluation and safety | Regression suite and release gates |
| 6 / Week 6 | Cost and routing | Cost per successful task, model trade-offs |
| 7 / Week 7 | Second agent | Validate shared platform contracts with FinOps |
| 8 / Week 8 | Portfolio | Benchmarks, reproducible demo, technical case study |

The schedule is a planning target, not a deadline. See [roadmap](docs/roadmap.md).

## 9. Repository guide

| Location | Purpose |
|---|---|
| [config/project.json](config/project.json) | Limits and deployment flags |
| [docs/phase-0/setup.md](docs/phase-0/setup.md) | Development setup |
| [docs/phase-0/secure-access.md](docs/phase-0/secure-access.md) | SSO configuration and verification |
| [docs/phase-0/aws-budget-guardrails.md](docs/phase-0/aws-budget-guardrails.md) | Cost control runbook |
| [docs/design-decisions/ADR-001-cost-first.md](docs/design-decisions/ADR-001-cost-first.md) | Initial architecture decision |
| [docs/journal/2026-12-24.md](docs/journal/2026-12-24.md) | Day 0 history |
| [docs/journal/2026-12-25.md](docs/journal/2026-12-25.md) | Day 1 history |
| [docs/linkedin-posts/README.md](docs/linkedin-posts/README.md) | Publication approach |
| [infrastructure/policies/](infrastructure/policies/) | Example IAM stop policy and sandbox SCP |
| [platform/cost_governance/ledger.py](platform/cost_governance/ledger.py) | Local single-process cost reservation prototype |
| [simulator/incidents/example.json](simulator/incidents/example.json) | Synthetic case with ground truth |
| [scripts/preflight.py](scripts/preflight.py) | Local-only environment checks |
| [tests/test_ledger.py](tests/test_ledger.py) | Four cost-ledger tests |
| agents/, dashboard/, benchmarks/, infrastructure/cdk/ | Planned implementation areas |

## 10. Learning and publication workflow

For each milestone: study the concepts, record alternatives and trade-offs, implement incrementally, run local and negative tests, measure real outcomes and cost, record cleanup, add an ADR if the decision is durable, and draft a public summary only after evidence exists.

Potential LinkedIn series:

1. Building an enterprise agent platform on a personal budget.
2. Agent harnesses from first principles.
3. Identity and permissioning for LLM-driven software.
4. MCP gateway and action authorization.
5. Guardrails beyond prompt engineering.
6. Execution replay, memory and feedback loops.
7. Cost per successful task and runaway-agent controls.
8. Build versus adopt: what AgentCore actually provides.

Metrics to collect: task success, diagnosis accuracy, blocked unsafe actions on defined tests, execution latency, tokens, estimated and actual spend, replay/recovery success, and model/routing quality. Report sample size, test design and limitations. Never publish fabricated metrics, credentials, private account identifiers, tokens, employer data or unreviewed logs.

## 11. Reference links

- [AWS AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/)
- [AWS Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)
- [AWS AI cost budgets and Bedrock blocking](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html)
- [AWS Budget Actions](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html)
- [AWS Organizations SCP syntax](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_syntax.html)
- [IAM Identity Center CLI configuration](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)
- [MCP security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices)
- [FinOps for AI](https://www.finops.org/wg/finops-for-ai-overview/)

Pricing and feature behavior can change. Verify official rates before each paid experiment.

## 12. Project maintenance

Update this README after each significant milestone; add dated entries to docs/journal, keep a running record of what is verified versus reported, and track actual cost and risks. Keep private environment configuration out of version control. Before publishing, review the repository for identifiers and credentials.

**Current gate: Phase 0 is not complete until identity, budget blocking and sandbox restrictions are verified.**

## IaC and development workflow update (2026-12-25)

Created the initial resource-free Python CDK preview scaffold under infrastructure/cdk with stack boundaries, pinned direct dependencies and a local test. CDK CLI 2.1120.0 and Python CDK dependencies installed; npm lockfile exists and local synthesis verified (zero workload resources). Full Python transitive dependency lock still pending. No bootstrap/deploy has occurred. See [CDK guide](infrastructure/cdk/README.md), [ADR-002](docs/design-decisions/ADR-002-infrastructure-as-code.md), and [development workflow](docs/development-workflow.md). Open OpsPilot itself in VS Code; project AGENTS.md and README carry durable context.

## Phase 1.1 update — Local mock agent harness (2026-12-25)
A working model-free execution loop is now implemented in `opspilot/`. It invokes four read-only synthetic incident tools via a typed model-adapter contract, enforces a separate allowlist and task scope, limits execution iterations, refuses remediation calls, and writes structured JSONL events when requested. Run from root:

```powershell
python -m unittest discover -s tests -v
python -m opspilot --trace
```

Verified: 12/12 local tests passed (8 harness + 4 budget ledger). The mock demonstration completed with 5 mock model decisions, 4 tool calls and a possible payment configuration regression diagnosis; remediation was only recommended, not carried out. Model inference cost $0. No AWS calls. See [Phase 1.1 notes](docs/phase-1/agent-harness.md). This is a scripted surrogate, not evidence of LLM quality; cloud deployment remains disabled pending Phase 0 verification and owner approval.

For a line-by-line execution and debugging guide, see [Phase 1 code walkthrough](docs/phase-1/code-walkthrough.md).

VS Code: select **OpsPilot: Debug local agent** in Run and Debug, then press F5. The checked-in launch configuration runs the package as a module with the Windows project virtual environment; see the walkthrough for details.

## Phase 1.2a - Offline Bedrock adapter (2026-12-27, verified 2026-12-28)

Added a Converse-shaped decision adapter, fixture transport, pre-call cost reservation and post-call token reconciliation; the harness retains tool authorization. See [adapter walkthrough](docs/phase-1/bedrock-adapter.md) and [ADR-003](docs/design-decisions/ADR-003-bedrock-adapter.md).

```powershell
python -m unittest discover -s tests -v
python -m opspilot --model bedrock-fixture --trace
```

23 local tests passed. Fixture completed with five decisions, four tool calls, 5015 fake input tokens, 400 fake output tokens and $0.007015 simulated cost using illustrative rates. Actual AWS cost $0; no AWS calls or deployment. Debug using **OpsPilot: Debug Bedrock fixture**. Live Bedrock access, current pricing, SDK behavior and account cost protections remain unverified. No live client or CLI option exists yet.
