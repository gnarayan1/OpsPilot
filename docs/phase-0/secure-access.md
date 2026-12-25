# Secure CLI access — IAM Identity Center

Management root is used only for bootstrap; verify MFA and do not create root keys. Enable an organization instance in us-east-1 if none exists, single-region, AWS-owned key (avoid customer-managed key charges). Never create a duplicate existing instance. Create a personal named user, require MFA and assign a sandbox-only permission set. Initially use AdministratorAccess only for human setup in OpsPilot-Sandbox, subject to SCPs; agent runtime must use separate least-privilege roles. Do not assign management-account permissions to the development profile. Prefer group assignments and short session duration.

Install current-user AWS CLI v2 using https://awscli.amazonaws.com/AWSCLIV2-User.msi then reopen PowerShell.

1. aws configure sso --profile opspilot
2. Session name opspilot; start URL copied privately from IAM Identity Center Settings; SSO region is the instance region (planned us-east-1); default registration scope sso:account:access; choose only OpsPilot-Sandbox and its permission set; default CLI region us-east-1, output json.
3. aws sso login --profile opspilot
4. aws sts get-caller-identity --profile opspilot
5. Compare Account with sandbox account ID shown in Organizations; ARN should indicate assumed role, never root. Do not share secrets or token caches, and avoid posting IDs publicly. If mismatched, stop; no deployment.

Do not invoke Bedrock or deploy infrastructure until budgets and SCP attachment are verified. Use explicit --profile opspilot on every cloud command. Re-authenticate as needed. No AWS action performed by this document.

References: https://docs.aws.amazon.com/singlesignon/latest/userguide/organization-instances-identity-center.html ; https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html
