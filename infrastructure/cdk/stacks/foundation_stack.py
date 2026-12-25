"""A resource-free foundation preview; first real resources need approval."""
from aws_cdk import CfnOutput, Stack
from constructs import Construct

class FoundationStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        CfnOutput(self, "ScaffoldMode", value="preview-only")
