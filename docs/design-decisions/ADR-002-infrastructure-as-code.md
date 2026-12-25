# ADR-002 — Infrastructure as code going forward (proposed)
Date: 2026-12-25

## Context
Phase 0 established account, billing guardrails, SCPs and IAM Identity Center interactively. These are security/bootstrap controls; the existing objects must not be recreated, overwritten or destroyed by application stacks.

## Proposed decision
Use AWS CDK v2 with Python and CloudFormation as the source of truth for OpsPilot application infrastructure. Retain organization/bootstrap controls in the management account as separately documented, manually managed controls until a reviewed import or dedicated governance IaC workflow is warranted. Start with local harness, then synthesize and test a minimal stack before any deployment. Use L2 constructs when available, CloudFormation L1 constructs for newer supported AgentCore resources, and a reviewed SDK lifecycle script only for features without IaC coverage.

## Alternatives
Terraform/OpenTofu: portable multi-provider workflow, but additional state/provider management. Raw CloudFormation: transparent, less abstraction, more verbose. Console: useful for exploration and account bootstrap but difficult to reproduce and review.

## Safety and deployment
Use explicit sandbox profile and a verified account/region guard. No bootstrap, deploy, paid call, auto-deployment or destroy without user approval. CDK bootstrap creates S3/ECR/IAM resources and may incur storage charges. Do not bootstrap the management account. Use project tags, short log retention, no always-on infrastructure, and deliberate removal policies. Run unit tests and synth first, review diff and cost, deploy with approval, validate results and reconcile charges, then tear down experiment resources safely. Existing budgets and SCPs remain outside application stack lifecycle. Keep private deployment settings, credentials, CDK outputs/context and resource IDs out of published artifacts. IaC does not guarantee a spending cap; retain existing budget safeguards.

## Consequences
Repeatable demos, reviewable changes, rollback and stronger portfolio evidence. Costs and permissions require explicit review. CloudFormation support varies by AgentCore feature/region; verify when implementing.

References: https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping.html ; https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-gateway.html
