# ADR-003 - Bedrock adapter boundary and cost reservation
Date: 2026-12-27; status: accepted for offline prototype.

Decision: implement a provider adapter using Converse tool schemas and a stateless prompt containing task and observations. Pre-count input; reserve counted input plus capped output using Decimal; reconcile provider-reported usage before processing a decision. Retain reservations on unknown transport outcomes and refuse further calls. Reject ambiguous multi-tool output. The harness and simulator retain independent tool authorization. Wire only the fixture transport into the CLI.

Alternatives: real client immediately (spending and unverified controls); AgentCore Harness immediately (less visibility into orchestration); mock only (no provider contract learning); native conversational history (richer context but tool-result correlation and state management required).

Consequences: easy local replay and debugging; repeated evidence increases prompt size. Fixture rates and counts test mechanics only. Live model support, pricing, SDK validation, retries/timeouts, durable shared cost ledger and billing reconciliation remain open. The account-level budget is not a guaranteed hard cap.
