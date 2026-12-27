"""Run the synthetic investigation using only local deterministic tools."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from .mock_model import MockIncidentModel
from .runtime import AgentHarness, RunLimits
from .simulator import IncidentTools

def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true", help="Write synthetic JSONL trace under ignored artifacts/")
    args = parser.parse_args()
    config = json.loads((root / "config/project.json").read_text(encoding="utf-8-sig"))
    if config["deployment"]["cloud_enabled"] is not False:
        raise RuntimeError("This mock-only command requires cloud deployment to remain disabled")
    limits = config["spend"]
    tools = IncidentTools(root / "simulator/incidents/example.json")
    result = AgentHarness(MockIncidentModel(), tools, RunLimits(
        limits["max_llm_calls_per_run"], limits["max_tool_calls_per_run"], limits["max_runtime_seconds"]
    )).run(tools.service)
    summary = asdict(result)
    summary.pop("trace")
    if args.trace:
        folder = root / "artifacts" / "traces"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{result.run_id}.jsonl"
        path.write_text("".join(json.dumps(e) + "\n" for e in result.trace), encoding="utf-8")
        summary["trace_file"] = str(path.relative_to(root))
    print(json.dumps(summary, indent=2))
    return 0 if result.status == "completed" else 1

if __name__ == "__main__":
    raise SystemExit(main())
