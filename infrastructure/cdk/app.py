"""Offline CDK scaffold. No AWS lookups or workload resources."""
import json
from pathlib import Path
from aws_cdk import App, Tags
from stacks.foundation_stack import FoundationStack

ROOT = Path(__file__).resolve().parents[2]
config = json.loads((ROOT / "config/project.json").read_text(encoding="utf-8-sig"))
if config["deployment"]["cloud_enabled"] is not False:
    raise RuntimeError("Cloud deployment is not implemented in this scaffold.")

app = App(analytics_reporting=False)
stack = FoundationStack(app, "OpsPilotFoundationPreview")
for key, value in config["tags"].items():
    Tags.of(stack).add(key, value)
app.synth()
