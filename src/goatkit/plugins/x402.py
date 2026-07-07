"""x402 payment plugin — create, authorize, settle, and cancel payments.

Mirrors @goatnetwork/agentkit plugins/x402.
"""

from pydantic import BaseModel, Field
import httpx

from goatkit.core.action import ActionDefinition, ActionContext


class CreatePaymentInput(BaseModel):
    to: str = Field(..., description="Recipient address")
    asset: str = Field(..., description="Asset symbol or address (e.g., 'USDC', 'GOAT')")
    amount: str = Field(..., description="Payment amount in base units")
    from_address: str | None = Field(None, description="Optional payer address override")
    expires_at: int | None = Field(None, description="Optional expiry timestamp")
    idempotency_key: str | None = Field(None, description="Idempotency key for safe retry")


class SubmitSignatureInput(BaseModel):
    payment_id: str = Field(..., description="Payment ID from create")
    signature: str = Field(..., description="EIP-712 typed data signature")


class PaymentStatusInput(BaseModel):
    payment_id: str = Field(..., description="Payment ID to check")


class CancelPaymentInput(BaseModel):
    payment_id: str = Field(..., description="Payment ID to cancel")


class HttpMerchantGateway:
    """HTTP client for x402 merchant gateway API."""

    def __init__(self, base_url: str, api_key: str | None = None, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._client = httpx.Client(timeout=timeout)

    def _headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["Authorization"] = f"Bearer {self.api_key}"
        return h

    def create_payment_intent(self, params: dict) -> dict:
        resp = self._client.post(
            f"{self.base_url}/api/v1/payments",
            json=params,
            headers=self._headers(),
        )
        resp.raise_for_status()
        return resp.json()

    def get_payment_status(self, payment_id: str) -> dict:
        resp = self._client.get(
            f"{self.base_url}/api/v1/payments/{payment_id}",
            headers=self._headers(),
        )
        resp.raise_for_status()
        return resp.json()

    def submit_authorization(self, payment_id: str, signature: str) -> dict:
        resp = self._client.post(
            f"{self.base_url}/api/v1/payments/{payment_id}/authorize",
            json={"signature": signature},
            headers=self._headers(),
        )
        resp.raise_for_status()
        return resp.json()

    def cancel_payment(self, payment_id: str) -> dict:
        resp = self._client.post(
            f"{self.base_url}/api/v1/payments/{payment_id}/cancel",
            headers=self._headers(),
        )
        resp.raise_for_status()
        return resp.json()


def create_payment_action(gateway: HttpMerchantGateway) -> ActionDefinition:
    """Create an x402 payment intent."""
    async def execute(ctx: ActionContext, inp: CreatePaymentInput) -> dict:
        return gateway.create_payment_intent(inp.model_dump(exclude_none=True))

    return ActionDefinition(
        name="goat.x402.payment.create",
        description="Create an x402 payment intent via the merchant gateway API",
        risk_level="medium",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=CreatePaymentInput,
        execute=execute,
    )


def submit_signature_action(gateway: HttpMerchantGateway) -> ActionDefinition:
    """Submit an EIP-712 signature to authorize an x402 payment."""
    async def execute(ctx: ActionContext, inp: SubmitSignatureInput) -> dict:
        return gateway.submit_authorization(inp.payment_id, inp.signature)

    return ActionDefinition(
        name="goat.x402.payment.submit_signature",
        description="Submit an EIP-712 typed data signature to authorize an x402 payment",
        risk_level="medium",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=SubmitSignatureInput,
        execute=execute,
    )


def payment_status_action(gateway: HttpMerchantGateway) -> ActionDefinition:
    """Check the status of an x402 payment."""
    async def execute(ctx: ActionContext, inp: PaymentStatusInput) -> dict:
        return gateway.get_payment_status(inp.payment_id)

    return ActionDefinition(
        name="goat.x402.payment.status",
        description="Check the status of an x402 payment",
        risk_level="read",
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=PaymentStatusInput,
        execute=execute,
    )


def cancel_payment_action(gateway: HttpMerchantGateway) -> ActionDefinition:
    """Cancel an x402 payment."""
    async def execute(ctx: ActionContext, inp: CancelPaymentInput) -> dict:
        return gateway.cancel_payment(inp.payment_id)

    return ActionDefinition(
        name="goat.x402.payment.cancel",
        description="Cancel an x402 payment",
        risk_level="medium",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=CancelPaymentInput,
        execute=execute,
    )