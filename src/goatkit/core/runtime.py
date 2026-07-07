"""Execution runtime — orchestrates action execution with policy, retry, and idempotency.

Mirrors ExecutionRuntime from @goatnetwork/agentkit core.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any

from .action import ActionContext, ActionDefinition
from .policy import PolicyEngine, PolicyDecision
from .errors import AgentkitRuntimeError, ErrorCodes, normalize_error

logger = logging.getLogger("goatkit.runtime")


@dataclass
class ExecutionConfig:
    """Runtime configuration."""

    max_retries: int = 2
    retry_delay_ms: int = 200
    timeout_ms: int = 30000
    idempotency_enabled: bool = True


@dataclass
class ExecutionResult:
    """Result of action execution."""

    ok: bool
    output: Any = None
    error: str | None = None
    policy_decision: PolicyDecision | None = None
    duration_ms: float = 0.0


class ExecutionRuntime:
    """Orchestrates action execution with policy enforcement and retry logic."""

    def __init__(
        self,
        policy: PolicyEngine,
        config: ExecutionConfig | None = None,
    ):
        self.policy = policy
        self.config = config or ExecutionConfig()

    async def run(
        self,
        action: ActionDefinition,
        ctx: ActionContext,
        input_data: Any,
    ) -> ExecutionResult:
        """Execute an action with policy check + retry logic."""
        start = time.time()

        # Policy check
        decision = self.policy.check(
            action.name,
            action.risk_level,
            ctx.network,
            ctx.caller,
        )

        if not decision.allowed:
            return ExecutionResult(
                ok=False,
                error=decision.reason or "Policy blocked",
                policy_decision=decision,
                duration_ms=(time.time() - start) * 1000,
            )

        # Validate input
        if action.input_schema and input_data is not None:
            if isinstance(input_data, dict):
                input_data = action.input_schema(**input_data)
            elif not isinstance(input_data, action.input_schema):
                raise AgentkitRuntimeError(
                    f"Expected input type {action.input_schema.__name__}, got {type(input_data).__name__}",
                    ErrorCodes.INVALID_INPUT,
                )

        # Execute with retry
        last_error = None
        for attempt in range(self.config.max_retries + 1):
            try:
                result = await asyncio.wait_for(
                    action.execute(ctx, input_data),
                    timeout=self.config.timeout_ms / 1000,
                )
                return ExecutionResult(
                    ok=True,
                    output=result,
                    policy_decision=decision,
                    duration_ms=(time.time() - start) * 1000,
                )
            except asyncio.TimeoutError:
                last_error = AgentkitRuntimeError(
                    f"Action '{action.name}' timed out after {self.config.timeout_ms}ms",
                    ErrorCodes.TIMEOUT,
                )
                break
            except Exception as e:
                last_error = normalize_error(e)
                if attempt < self.config.max_retries:
                    delay = self.config.retry_delay_ms / 1000 * (2 ** attempt)
                    logger.warning(
                        f"Retry {attempt + 1}/{self.config.max_retries} for "
                        f"'{action.name}': {last_error}. Waiting {delay}s"
                    )
                    await asyncio.sleep(delay)

        return ExecutionResult(
            ok=False,
            error=str(last_error),
            policy_decision=decision,
            duration_ms=(time.time() - start) * 1000,
        )