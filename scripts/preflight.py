"""Local-only readiness checks; no AWS API calls."""
import json
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = json.loads((root / "config/project.json").read_text(encoding="utf-8-sig"))
assert config["spend"]["routine_target_usd"] < config["spend"]["project_stop_actual_usd"] < config["spend"]["monthly_target_usd"]
assert config["deployment"]["cloud_enabled"] is False
print(f"Python: {sys.version.split()[0]} (recommend 3.13)")
for command in ("aws", "git", "node"):
    print(f"{command}: {'available' if shutil.which(command) else 'not found on PATH'}")
print("Local configuration: OK. Cloud deployment disabled.")
print("AWS budget and identity must be verified separately; no network calls made.")
