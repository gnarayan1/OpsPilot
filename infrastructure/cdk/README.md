# OpsPilot Infrastructure — AWS CDK v2 (Python)

This is the initial **local-only** scaffold. It intentionally defines no workload resources. Only FoundationStack is instantiated; other files describe planned boundaries. The root config cloud_enabled flag is false, and the app refuses to run if it changes until a real deployment workflow exists.

## Local setup (no AWS resource provisioning)
Use Python 3.13 or another supported interpreter and install the pinned packages when internet access is available. Node.js 24 is installed. From this CDK directory:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install
python -m unittest discover -s tests -v
npm run synth
```

If PowerShell activation is restricted, use the venv Python directly and activate in an approved shell before synthesis. The local assistant could not execute the Windows Store Python 3.13 installation; verify on your own machine. CDK dependencies were not installed in the current session. Direct dependency versions are pinned; full npm lockfile and reproducible Python dependency resolution should be generated after installation, reviewed and committed. Do not manually fabricate a lockfile.

## Deployment safety
Do not run cdk bootstrap, deploy or destroy. Do not configure automated GitHub deployment. For the eventual workflow, verify identity with explicit opspilot profile, require owner approval, review costs/diff, and inspect cleanup behavior. Cloud-enabled flags are an application safeguard, not an IAM security boundary; AWS SCPs, permissions and budgets remain essential.

cdk synth --no-lookups (via npm run synth) generates local CloudFormation templates without live context lookups. cdk.out is excluded from Git. The current empty preview is not a deployed stack or a complete infrastructure implementation.

See ../../docs/design-decisions/ADR-002-infrastructure-as-code.md.
