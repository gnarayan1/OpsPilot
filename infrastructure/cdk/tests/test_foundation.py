"""Local CDK test; skipped if CDK dependencies are not installed."""
import unittest
try:
    from aws_cdk import App
    from aws_cdk.assertions import Template
    from stacks.foundation_stack import FoundationStack
except ModuleNotFoundError as exc:
    if exc.name not in {"aws_cdk", "constructs"}:
        raise
    App = None

@unittest.skipIf(App is None, "Install pinned CDK Python dependencies first")
class FoundationTests(unittest.TestCase):
    def test_preview_contains_no_application_resources(self):
        stack = FoundationStack(App(analytics_reporting=False), "TestFoundation")
        template = Template.from_stack(stack).to_json()
        self.assertEqual(template.get("Resources", {}), {})
        self.assertIn("ScaffoldMode", template.get("Outputs", {}))
