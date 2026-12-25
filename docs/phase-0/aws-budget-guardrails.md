# Phase 0 — AWS spending protection

**Do not provision resources or invoke paid models until this checklist is complete.**
AWS Budgets is delayed, not a hard account-wide cap. A $50 monthly budget cannot guarantee an actual bill below $50. Use multiple controls and keep substantial headroom.

## A. Verify scope (owner action)
- Verify this is a personal account, not an employer account.
- Determine whether existing AWS workloads or subscriptions use this account. Never apply a broad deny to unrelated workloads or a shared administrator.
- Determine if it is standalone, an Organizations management account, or a member account.
- Review current month actual and forecast costs, active resources in all regions, recurring subscriptions and existing budgets. Do not delete unfamiliar resources.
- Verify MFA and use a non-root development identity. Never share passwords, MFA codes or access keys.
- If current account spend is significant, consider a separate dedicated member account and account-scoped controls; do not create one without owner approval.

## B. Account-wide early warning (console, no provisioning)
1. Sign in to the personal AWS Console. Open https://console.aws.amazon.com/cost-management/ then Budgets.
2. Create budget > Customize (advanced) > Cost budget. Name: Personal-AWS-50-Monthly (check for an existing equivalent first).
3. Monthly, recurring, fixed $50, all services and regions. Review cost types; include taxes, recurring fees and credits/discounts treatment as desired for the bill. Do not filter this warning by project.
4. Add actual notifications at $5, $15, $25, $35 and $45 (10%, 30%, 50%, 70%, 90%). Add a forecast notification at $50 if supported/available. If the UI limits alert count, prioritize $5, $25, $35 and $45 actual plus the $50 forecast.
5. Set your own email address and verify confirmation as applicable. Do not put email or account ID in the public repo.
6. Check the Budgets details and current spend. If already near a threshold, pause paid work. Budget alarms can arrive late.

## C. Faster model-specific monitoring
Create an AI cost budget for Bedrock, all models, $15 monthly, with alerts at 33%, 67%, 100% ($5/$10/$15) if available. Use account-wide scope only if you understand impact on other Bedrock workloads. AI cost budgets update within minutes for covered usage; they do not cover every AWS charge.
Automatic Bedrock blocking requires AWS Organizations management account, SCPs enabled, and a member account target (not the management account itself or a standalone account). It blocks new model requests when metered spend reaches 100%, not all AgentCore/other AWS services. For a standalone account use alerts + the scoped IAM action below. Do not enroll the account in Organizations just to enable this feature without discussing trade-offs.
Reference: https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html

## D. Automatic project-specific stop (configure once roles exist)
- Create dedicated OpsPilot caller and execution roles with least privilege; no shared administrator role.
- Attach a customer-managed explicit deny policy to ONLY the project-specific roles through an AWS Budgets action. See infrastructure/policies/budget-stop.example.json (example, not installed).
- Budget target: $30 actual spending for project costs if cost allocation tags are activated and sufficiently visible; otherwise use an account-wide $30 threshold only after owner confirms this is appropriate, with the action still scoped to OpsPilot roles.
- AWS Budgets service role needs narrowly scoped permissions to attach the stop policy to the designated roles. Configure an automatic action and notification; review policy, target roles and action status. First two action-enabled budgets are free monthly; check existing ones.
- Denying new Bedrock and AgentCore runtime calls is not equivalent to canceling running workflows, storage/network charges or other identities. Maintain cleanup access and stop existing sessions explicitly. Do not target the root or shared roles.
- Test the deny on a project test role with IAM policy simulation and verify no paid invocation occurs. Verify the stop action is active before deploying agents. Document monthly reset and manual recovery; inspect bill before resuming.
- Activate Project cost allocation tag once resources exist and tag is available. Keep account-wide alerts irrespective of tagging.

## E. Prevent new usage at source
- Phase 1: local-only client, no scheduler, no public ingress, no persistent server. No Bedrock or AgentCore access from unrelated roles.
- Use on-demand model, strict max tokens, one concurrent run and no automatic retries. Enforce shared budget reservation in a durable store before enabling cloud concurrency. Local demo ledger is not a distributed enforcement mechanism.
- $1/day estimated model/tool allowance, $0.10/run, 20 runs/day, 10 model calls, 15 tool calls; stop at $20 routine estimate/month and reconcile billed usage before resuming. Model costs are estimated, other AWS services are not covered by the local ledger.
- Runtime idle 60 seconds where supported, short session lifetime, explicitly stop sessions. Log retention 7 days, S3 lifecycle, no NAT, EKS, RDS, provisioned throughput, scheduled runs or public endpoints in Phase 0/1.
- At $25 actual pause and reconcile; at $30 project threshold deny; keep $20 headroom. If any unexplained spend, stop paid requests immediately and investigate.

## Sign-off (do not mark without verification)
- [ ] Account ownership/type and existing spend checked
- [ ] MFA/non-root identity
- [ ] $50 account-wide actual + forecast alerts verified
- [ ] $15 Bedrock AI budget (or availability documented)
- [ ] Dedicated project roles, scoped stop action and verification plan
- [ ] No paid deployment until controls verified with owner

Sources (checked 2026-12-24):
- https://docs.aws.amazon.com/cost-management/latest/userguide/create-cost-budget.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/bcm-lite-view-budget.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/create-ai-cost-budget.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-block-bedrock.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html
- https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-configure.html
- https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/
