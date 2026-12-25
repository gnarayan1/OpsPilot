# OpsPilot project instructions

This is a hands-on AWS agent platform learning project for agentic AI engineering and platform leadership skills. Work incrementally, explain what is being built and why, and record decisions and measured results in README.md and docs/journal.

## Non-negotiable spending and safety boundaries
- Treat $50/month as the owner's intended maximum AWS spend, not an AWS-guaranteed cap. Routine target $20/month; do not consume budget unnecessarily.
- Before any cloud mutation or paid call, check the intended sandbox account using the explicit opspilot profile; stop if the identity cannot be verified or is not the intended member account.
- Require explicit owner approval before provisioning, deploying, running a paid model/evaluation, or modifying AWS policies; explain expected cost and cleanup plan first. Read-only checks should be bounded and use commands that do not incur unnecessary costs.
- Do not use root credentials, default profiles, unrestricted agent credentials, or long-lived secrets. Keep agent roles least privilege. Never print secrets, account identifiers or session tokens in public artifacts.
- Cloud deployment is disabled in config/project.json until Phase 0 sign-off. Never silently override that gate. Avoid always-on services, public endpoints, NAT gateways, EKS, RDS, OpenSearch and provisioned inference.
- Use synthetic data and simulated remediation. No employer/customer data, production systems or external public usage.
- Read relevant installed AWS skills when available and verify official documentation. Validate any newly generated policy using IAM Access Analyzer when available; explicitly state validation limitations.
- Test locally first. Record actual vs estimated costs, outcomes, safety tests, assumptions, unresolved risks, and all AWS changes. Never imply an unverified control passed.

## Workflow
Start with README.md and the latest journal entry. Keep changes within the OpsPilot repository. Prefer small runnable milestones and reproducible tests. Write ADRs for significant architecture choices. Do not publish to GitHub/LinkedIn without the owner's review and authorization.
