"""Error types for goatkit-python."""


class ErrorCodes:
    """Standard error codes matching @goatnetwork/agentkit conventions."""

    INVALID_INPUT = "INVALID_INPUT"
    ACTION_NOT_FOUND = "ACTION_NOT_FOUND"
    POLICY_BLOCKED = "POLICY_BLOCKED"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    NETWORK_UNSUPPORTED = "NETWORK_UNSUPPORTED"
    WALLET_ERROR = "WALLET_ERROR"
    IDEMPOTENCY_VIOLATION = "IDEMPOTENCY_VIOLATION"
    TIMEOUT = "TIMEOUT"
    RETRY_EXHAUSTED = "RETRY_EXHAUSTED"


class AgentkitError(Exception):
    """Base error for goatkit-python."""

    def __init__(self, code: str, message: str, details: dict | None = None):
        self.code = code
        self.details = details or {}
        super().__init__(f"[{code}] {message}")


class AgentkitRuntimeError(AgentkitError):
    """Error raised during action execution."""

    def __init__(self, message: str, code: str | None = None, details: dict | None = None):
        super().__init__(code or ErrorCodes.EXECUTION_FAILED, message, details)


def normalize_error(error: Exception) -> AgentkitRuntimeError:
    """Wrap any exception into AgentkitRuntimeError."""
    if isinstance(error, AgentkitRuntimeError):
        return error
    return AgentkitRuntimeError(str(error), ErrorCodes.EXECUTION_FAILED)