"""Action provider — registry for discovering and managing actions."""

from __future__ import annotations

from goatkit.core.action import ActionDefinition, ActionContext


class ActionProvider:
    """Registry that manages action discovery and tool manifest generation.

    Mirrors ActionProvider from @goatnetwork/agentkit providers.
    """

    def __init__(self):
        self._actions: dict[str, ActionDefinition] = {}

    def register(self, action: ActionDefinition):
        """Register a single action."""
        self._actions[action.name] = action

    def register_many(self, actions: list[ActionDefinition]):
        for a in actions:
            self.register(a)

    def get(self, name: str) -> ActionDefinition | None:
        return self._actions.get(name)

    def list(self) -> list[ActionDefinition]:
        return list(self._actions.values())

    def openai_tools(self) -> list[dict]:
        """Generate OpenAI function-calling tool definitions for all actions."""
        return [a.to_openai_tool() for a in self._actions.values()]

    def tool_names(self) -> list[str]:
        return list(self._actions.keys())