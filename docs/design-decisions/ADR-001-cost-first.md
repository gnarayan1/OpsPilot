# ADR-001 — Cost-first architecture (proposed)
Date: 2026-12-24
Decision: Local harness first, usage-based AWS services only when justified, then selective AgentCore adoption. $50/month intended ceiling; $20 routine target; $30 project stop target.
Alternatives: Always-on ECS/EC2/EKS (idle costs and complexity); full AgentCore from day one (faster but obscures comparisons); entirely local (no AWS hands-on).
Consequences: Slower phased integration; better cost attribution and architectural learning. Budget alarms can lag and a role-scoped deny is not a hard cap. Never target unrelated roles.
Validation: record actual spend after each experiment, compare cost and quality, teardown resources, document trade-offs.
