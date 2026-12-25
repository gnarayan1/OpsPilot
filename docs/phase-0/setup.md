# Phase 0 setup — Windows

1. Review aws-budget-guardrails.md and confirm AWS account scope before creating cloud resources.
2. Install official AWS CLI v2, currently missing from PATH. Current-user MSI (no admin needed): https://awscli.amazonaws.com/AWSCLIV2-User.msi . Reopen PowerShell and check `aws --version`. Official docs: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html
3. Use Python 3.13 for compatibility with the ecosystem, rather than bleeding-edge 3.15. Confirm `py -3.13 --version`. Node 24 and Git are already present. No packages required yet.
4. From the OpsPilot directory, run:
   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe scripts\preflight.py
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
5. When dedicated non-root identity exists, use AWS CLI short-lived credentials: IAM Identity Center via `aws configure sso --profile opspilot` and `aws sso login --profile opspilot`, or supported console login via `aws login --profile opspilot` with authorized non-root identity. See https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html and https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html. Do not create long-lived keys if avoidable; do not paste credentials in chat.
6. Verify identity privately: `aws sts get-caller-identity --profile opspilot`. Match account ID and role to your intended personal account, never paste response publicly.
7. Only after budget controls and scoped roles are verified, confirm model availability in us-east-1, permissions, and approve a single paid smoke test. No automatic paid step included.
8. CDK will be added in Phase 1/2 when necessary. Bootstrap itself creates resources; do not bootstrap now.

Acceptance: preflight and unit tests pass; budget checklist sign-off by owner; account scope confirmed; identity authenticated; safe one-call smoke test separately approved.

Environment note: Python 3.13 is listed, but the Windows Store executable could not be started from the current tool environment. For the dependency-free Phase 0 checks, use **python scripts/preflight.py** and **python -m unittest discover -s tests -v** (verified with Python 3.15.1). Before installing SDKs, verify a supported Python 3.13 installation.
