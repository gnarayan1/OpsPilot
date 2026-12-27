import unittest
from pathlib import Path
from opspilot.contracts import ToolCall
from opspilot.mock_model import MockIncidentModel
from opspilot.runtime import AgentHarness, RunLimits
from opspilot.simulator import IncidentTools

FIXTURE = Path(__file__).resolve().parents[1] / "simulator" / "incidents" / "example.json"

class FixedModel:
    def __init__(self, call):
        self.call = call
    def decide(self, task, observations):
        return self.call

class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.tools = IncidentTools(FIXTURE)

    def test_investigation_finishes_with_approval(self):
        run = AgentHarness(MockIncidentModel(), self.tools, RunLimits()).run("order-service")
        self.assertEqual(run.status, "completed")
        self.assertIn("payment", run.result.diagnosis.lower())
        self.assertTrue(run.result.approval_required)
        self.assertEqual((run.model_calls, run.tool_calls), (5, 4))
        self.assertEqual(run.estimated_cost_usd, "0.00")
        self.assertEqual([event["sequence"] for event in run.trace], list(range(1, len(run.trace) + 1)))
        self.assertEqual(run.trace[-1]["event"], "run_finished")

    def test_unknown_tool_denied(self):
        run = AgentHarness(FixedModel(ToolCall("delete_database", {"service": "order-service"})), self.tools, RunLimits()).run("order-service")
        self.assertEqual((run.status, run.tool_calls), ("blocked", 0))

    def test_simulated_rollback_denied(self):
        run = AgentHarness(FixedModel(ToolCall("simulate_rollback", {"service": "order-service"})), self.tools, RunLimits()).run("order-service")
        self.assertEqual((run.status, run.tool_calls), ("blocked", 0))
        self.assertIn("approval", run.trace[-1]["reason"].lower())

    def test_out_of_scope_argument_denied(self):
        run = AgentHarness(FixedModel(ToolCall("query_logs", {"service": "inventory-service"})), self.tools, RunLimits()).run("order-service")
        self.assertEqual((run.status, run.tool_calls), ("blocked", 0))

    def test_tool_limit_stops_loop(self):
        run = AgentHarness(FixedModel(ToolCall("query_metrics", {"service": "order-service"})), self.tools, RunLimits(10, 2)).run("order-service")
        self.assertEqual((run.status, run.tool_calls), ("limit_exceeded", 2))

    def test_model_limit_stops_loop(self):
        run = AgentHarness(MockIncidentModel(), self.tools, RunLimits(1, 15)).run("order-service")
        self.assertEqual((run.status, run.model_calls), ("limit_exceeded", 1))

    def test_invalid_task_denied_before_model(self):
        run = AgentHarness(MockIncidentModel(), self.tools, RunLimits()).run("unrelated-service")
        self.assertEqual((run.status, run.model_calls), ("blocked", 0))

    def test_ground_truth_not_exposed(self):
        self.assertFalse(hasattr(self.tools, "ground_truth"))
        for name in self.tools.READ_TOOLS:
            self.assertNotIn("ground_truth", self.tools.invoke(ToolCall(name, {"service": "order-service"})))

if __name__ == "__main__":
    unittest.main()
