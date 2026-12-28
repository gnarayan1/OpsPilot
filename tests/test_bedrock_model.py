import unittest
from decimal import Decimal
from pathlib import Path
from opspilot.bedrock_fixture import FixtureConverseClient
from opspilot.bedrock_model import BedrockDecisionAdapter, InvalidModelResponse, TokenRates
from opspilot.contracts import Finish, Observation, ToolCall
from opspilot.cost_ledger import BudgetExceeded, Ledger
from opspilot.runtime import AgentHarness, RunLimits
from opspilot.simulator import IncidentTools

FIXTURE = Path(__file__).resolve().parents[1] / "simulator" / "incidents" / "example.json"


def adapter(client=None, budget="0.10", **kwargs):
    return BedrockDecisionAdapter(client or FixtureConverseClient(), "fixture-only",
                                  TokenRates(Decimal("1"), Decimal("5")), Ledger(budget), **kwargs)


class ScriptedClient:
    def __init__(self, response=None, fail=False):
        self.response, self.fail, self.calls = response, fail, 0

    def count_tokens(self, **kwargs):
        return {"inputTokens": 100}

    def converse(self, **kwargs):
        self.calls += 1
        if self.fail:
            raise TimeoutError()
        return self.response


def response(name="query_metrics", args=None, output=20):
    return {"stopReason": "tool_use", "output": {"message": {"role": "assistant", "content": [
        {"toolUse": {"name": name, "input": args if args is not None else {"service": "order-service"}, "toolUseId": "one"}}]}},
        "usage": {"inputTokens": 100, "outputTokens": output}}


class BedrockAdapterTests(unittest.TestCase):
    def test_fixture_end_to_end(self):
        client = FixtureConverseClient()
        model = adapter(client)
        run = AgentHarness(model, IncidentTools(FIXTURE), RunLimits()).run("order-service")
        self.assertEqual((run.status, run.model_calls, run.tool_calls), ("completed", 5, 4))
        self.assertEqual((client.count_calls, client.calls), (5, 5))
        self.assertTrue(run.result.approval_required)
        self.assertGreater(model.ledger.spent, 0)
        self.assertEqual(model.ledger.reserved, 0)
        self.assertEqual(run.estimated_cost_usd, "0.00")
        self.assertEqual(len([e for e in run.trace if e["event"] == "model_usage"]), 5)

    def test_request_contains_observations_and_limits(self):
        req = adapter(max_output_tokens=123).build_request("order-service", (Observation("query_metrics", {"error": 18}),))
        self.assertEqual(req["inferenceConfig"]["maxTokens"], 123)
        self.assertIn("query_metrics", req["messages"][0]["content"][0]["text"])
        names = {t["toolSpec"]["name"] for t in req["toolConfig"]["tools"]}
        self.assertNotIn("simulate_rollback", names)
        self.assertEqual(names, IncidentTools.READ_TOOLS | {"finish_investigation"})

    def test_pre_call_budget_blocks_inference(self):
        client = ScriptedClient(response())
        model = adapter(client, budget="0.0001")
        run = AgentHarness(model, IncidentTools(FIXTURE), RunLimits()).run("order-service")
        self.assertEqual(run.status, "limit_exceeded")
        self.assertEqual(client.calls, 0)

    def test_input_cap_blocks_inference(self):
        client = ScriptedClient(response())
        with self.assertRaises(BudgetExceeded):
            adapter(client, max_input_tokens=99).decide("order-service", ())
        self.assertEqual(client.calls, 0)

    def test_raw_usage_reconciled(self):
        model = adapter(ScriptedClient(response()))
        self.assertIsInstance(model.decide("order-service", ()), ToolCall)
        self.assertEqual(model.ledger.spent, Decimal("0.0002"))
        self.assertEqual(model.ledger.reserved, 0)

    def test_timeout_holds_reservation_and_blocks_more_calls(self):
        client = ScriptedClient(fail=True)
        model = adapter(client)
        with self.assertRaises(TimeoutError): model.decide("order-service", ())
        self.assertGreater(model.ledger.reserved, 0)
        with self.assertRaises(BudgetExceeded): model.decide("order-service", ())
        self.assertEqual(client.calls, 1)

    def test_bad_stop_reason_still_accounts_for_usage(self):
        bad = response(); bad["stopReason"] = "max_tokens"
        model = adapter(ScriptedClient(bad))
        with self.assertRaises(InvalidModelResponse): model.decide("order-service", ())
        self.assertGreater(model.ledger.spent, 0)
        self.assertEqual(model.ledger.reserved, 0)

    def test_multiple_calls_rejected(self):
        bad = response(); bad["output"]["message"]["content"] *= 2
        with self.assertRaises(InvalidModelResponse): adapter(ScriptedClient(bad)).decide("order-service", ())

    def test_harness_denies_unauthorized_proposal(self):
        for name, args in [("simulate_rollback", {"service": "order-service"}), ("query_logs", {"service": "other-service"})]:
            with self.subTest(name=name):
                model = adapter(ScriptedClient(response(name, args)))
                run = AgentHarness(model, IncidentTools(FIXTURE), RunLimits()).run("order-service")
                self.assertEqual((run.status, run.tool_calls), ("blocked", 0))

    def test_finish_forces_approval(self):
        model = adapter(ScriptedClient(response("finish_investigation", {"diagnosis": "possible regression", "recommendation": "review"})))
        self.assertEqual(model.decide("order-service", ()), Finish("possible regression", "review", True))

    def test_usage_beyond_quote_blocks_decision(self):
        model = adapter(ScriptedClient(response(output=1001)))
        with self.assertRaises(BudgetExceeded): model.decide("order-service", ())
        self.assertGreater(model.ledger.spent, 0)

if __name__ == "__main__": unittest.main()
