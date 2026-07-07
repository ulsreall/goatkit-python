"""Adapter package — converts Actions into AI framework tool formats."""

from .openai import to_openai_tools

__all__ = ["to_openai_tools"]