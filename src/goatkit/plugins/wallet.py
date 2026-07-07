"""Wallet plugin — balance checks, native/ERC20 transfers, approvals."""

from pydantic import BaseModel, Field

from goatkit.core.action import ActionDefinition, ActionContext
from goatkit.core.wallet import WalletProvider, EvmWalletProvider


class BalanceInput(BaseModel):
    address: str | None = Field(None, description="Address to check balance for (defaults to connected wallet)")


class TransferInput(BaseModel):
    to: str = Field(..., description="Recipient address")
    amount_wei: str = Field(..., description="Amount in wei")


class Erc20TransferInput(BaseModel):
    token_address: str = Field(..., description="ERC20 token contract address")
    to: str = Field(..., description="Recipient address")
    amount: str = Field(..., description="Amount in token decimals")


class Erc20ApproveInput(BaseModel):
    token_address: str = Field(..., description="ERC20 token contract address")
    spender: str = Field(..., description="Spender address")
    amount: str = Field(..., description="Amount to approve")


def wallet_balance_action(wallet: WalletProvider) -> ActionDefinition:
    """Create an action to check wallet balance."""
    async def execute(ctx: ActionContext, inp: BalanceInput) -> dict:
        address = inp.address or await wallet.get_address()
        balance = await wallet.get_balance(address)
        network = await wallet.get_network()
        return {
            "address": address,
            "balance_wei": balance,
            "network": network,
        }

    return ActionDefinition(
        name="wallet.balance",
        description="Check the native token balance of a wallet address",
        risk_level="read",
        networks=["*"],
        input_schema=BalanceInput,
        execute=execute,
    )


def transfer_native_action(wallet: WalletProvider) -> ActionDefinition:
    """Create an action to transfer native tokens."""
    async def execute(ctx: ActionContext, inp: TransferInput) -> dict:
        return await wallet.transfer_native(inp.to, inp.amount_wei)

    return ActionDefinition(
        name="wallet.transfer",
        description="Transfer native tokens to an address",
        risk_level="medium",
        requires_confirmation=True,
        networks=["*"],
        input_schema=TransferInput,
        execute=execute,
    )


def transfer_erc20_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Create an action to transfer ERC20 tokens."""
    async def execute(ctx: ActionContext, inp: Erc20TransferInput) -> dict:
        return await wallet.transfer_erc20(inp.token_address, inp.to, inp.amount)

    return ActionDefinition(
        name="wallet.transfer_erc20",
        description="Transfer ERC20 tokens to an address",
        risk_level="medium",
        requires_confirmation=True,
        networks=["*"],
        input_schema=Erc20TransferInput,
        execute=execute,
    )


def approve_erc20_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Create an action to approve ERC20 token spending."""
    async def execute(ctx: ActionContext, inp: Erc20ApproveInput) -> dict:
        return await wallet.approve_erc20(inp.token_address, inp.spender, inp.amount)

    return ActionDefinition(
        name="wallet.approve_erc20",
        description="Approve an ERC20 token spender",
        risk_level="high",
        requires_confirmation=True,
        networks=["*"],
        input_schema=Erc20ApproveInput,
        execute=execute,
    )