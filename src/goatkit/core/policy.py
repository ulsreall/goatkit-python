"""Policy engine — risk-based access control for action execution.

Controls which actions are allowed based on network, risk level,
and write permissions.
"""

from dataclasses import dataclass, field


@dataclass
class PolicyConfig:
    """Configuration for the policy engine."""

    allowed_networks: list[str] | None = None
    max_risk_without_confirm: str = "low"  # 'read' | 'low' | 'medium' | 'high'
    write_enabled: bool = True
    blocked_actions: list[str] = field(default_factory=list)


@dataclass
class PolicyDecision:
    """Result of a policy check."""

    allowed: bool
    reason: str | None = None
    requires_confirmation: bool = False


RISK_ORDER = {"read": 0, "low": 1, "medium": 2, "high": 3}


class PolicyEngine:
    """Risk-based policy engine for action authorization."""

    def __init__(self, config: PolicyConfig | None = None):
        self.config = config or PolicyConfig()

    def check(
        self,
        action_name: str,
        risk_level: str,
        network: str,
        caller: str | None = None,
    ) -> PolicyDecision:
        """Check if an action is allowed under current policy."""

        # Blocked actions
        if action_name in self.config.blocked_actions:
            return PolicyDecision(False, f"Action '{action_name}' is blocked by policy")

        # Network check
        allowed = self.config.allowed_networks
        if allowed and '*' not in allowed and network not in allowed:
            return PolicyDecision(
                False,
                f"Network '{network}' not in allowed networks: {self.config.allowed_networks}",
            )

        # Write check
        risk_level_num = RISK_ORDER.get(risk_level, 0)
        max_risk = RISK_ORDER.get(self.config.max_risk_without_confirm, 0)

        requires_confirmation = risk_level_num > max_risk

        if risk_level_num > 0 and not self.config.write_enabled:
            return PolicyDecision(
                False,
                "Write operations are disabled by policy",
            )

        return PolicyDecision(
            allowed=True,
            requires_confirmation=requires_confirmation,
            reason=f"Risk '{risk_level}' requires confirmation"
            if requires_confirmation
            else None,
        )