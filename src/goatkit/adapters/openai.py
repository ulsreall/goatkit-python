"""OpenAI adapter — converts goatkit actions to OpenAI function-calling tools."""

from goatkit.providers.action_provider import ActionProvider


def to_openai_tools(provider: ActionProvider) -> list[dict]:
    """Convert all registered actions to OpenAI function-calling tool definitions.

    Returns a list of tool dicts compatible with the OpenAI Chat Completions API.
    """
    return provider.openai_tools()


def to_openai_agents_tools(provider: ActionProvider) -> list[dict]:
    """Convert all registered actions to OpenAI Agents SDK tool definitions."""
    return [
        {
            "name": a.name,
            "description": a.description,
            "parameters": a.to_openai_tool()["function"]["parameters"],
        }
        for a in provider.list()
    ]