"""Action schema — core abstraction for goatkit-python actions.

Mirrors ActionDefinition from @goatnetwork/agentkit (TypeScript).

Each action is a self-contained unit of work with typed input/output,
risk classification, and network scope.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Protocol, runtime_checkable

from pydantic import BaseModel

RiskLevel = str  # 'read' | 'low' | 'medium' | 'high'


@dataclass
class ActionContext:
    """Context passed to every action execution."""

    trace_id: str
    network: str
    caller: str | None = None
    now: float = 0.0  # Unix timestamp ms
    idempotency_key: str | None = None
    access_token: str | None = None

    def __post_init__(self):
        if not self.now:
            import time
            self.now = time.time() * 1000


class ActionDefinition:
    """Schema for a single executable action.

    Mirrors the TypeScript ActionDefinition interface, with Pythonic
    input/output handling via Pydantic models.
    """

    def __init__(
        self,
        name: str,
        description: str,
        risk_level: RiskLevel = "read",
        requires_confirmation: bool = False,
        networks: list[str] | None = None,
        input_schema: type[BaseModel] | None = None,
        output_schema: type[BaseModel] | None = None,
        sensitive_output_fields: list[str] | None = None,
        sensitive_input_fields: list[str] | None = None,
        execute: Callable[[ActionContext, BaseModel], Any] | None = None,
    ):
        self.name = name
        self.description = description
        self.risk_level = risk_level
        self.requires_confirmation = requires_confirmation
        self.networks = networks or ["*"]
        self.input_schema = input_schema
        self.output_schema = output_schema
        self.sensitive_output_fields = sensitive_output_fields or []
        self.sensitive_input_fields = sensitive_input_fields or []
        self._execute = execute

    async def execute(self, ctx: ActionContext, input_data: BaseModel) -> Any:
        """Execute the action with validated input."""
        if self._execute is None:
            raise NotImplementedError(f"Action '{self.name}' has no execute handler")
        return await self._execute(ctx, input_data)

    def to_openai_tool(self) -> dict:
        """Convert this action to an OpenAI function-calling tool definition."""
        import json

        properties = {}
        required = []

        if self.input_schema:
            schema = self.input_schema.model_json_schema()
            properties = schema.get("properties", {})
            required = schema.get("required", [])

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }

    def __repr__(self) -> str:
        return f"Action(name='{self.name}', risk={self.risk_level}, nets={self.networks})"