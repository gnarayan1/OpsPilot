"""Run the synthetic investigation using only local deterministic tools."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from decimal import Decimal
from .mock_model import MockIncidentModel
from .bedrock_model import BedrockDecisionAdapter, TokenRates
from .bedrock_fixture import FixtureConverseClient
from .cost_ledger import Ledger
from .runtime import AgentHarness, RunLimits
from .simulator import IncidentTools

def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true", help="Write synthetic JSONL trace under ignored artifacts/")
    parser.add_argument("--model", choices=["mock", "bedrock-fixture"], default="mock", help="Local only; no live AWS model option")
    args = parser.parse_args()
    config = json.loads((root / "config/project.json").read_text(encoding="utf-8-sig"))
    if config["deployment"]["cloud_enabled"] is not False:
        raise RuntimeError("This mock-only command requires cloud deployment to remain disabled")
    limits = config["spend"]
    tools = IncidentTools(root / "simulator/incidents/example.json")
    model = MockIncidentModel() if args.model == "mock" else BedrockDecisionAdapter(
        FixtureConverseClient(), "fixture-only", TokenRates(Decimal("1"), Decimal("5")),
        Ledger(str(limits["agent_per_run_estimate_usd"])), limits["max_output_tokens_per_call"]
    )
    result = AgentHarness(model, tools, RunLimits(
        limits["max_llm_calls_per_run"], limits["max_tool_calls_per_run"], limits["max_runtime_seconds"]
    )).run(tools.service)
    summary = asdict(result)
    summary.pop("trace")
    if isinstance(model, BedrockDecisionAdapter):
        summary["fixture_usage"] = model.usage_snapshot()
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
