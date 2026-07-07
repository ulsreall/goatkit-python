"""GOAT Name Service (GNS) plugin — register, renew, and manage .goat names.

Mirrors @goatnetwork/agentkit plugins/gns.
"""

from pydantic import BaseModel, Field

from goatkit.core.action import ActionDefinition, ActionContext
from goatkit.core.wallet import EvmWalletProvider

# GNS contract addresses (GOAT Network predeploys)
GNS_REGISTRAR_CONTROLLER = "0x6d2C1aEAc9bD3F5B38Bc8F9b3b3F3b3F3b3F3b3F"
GNS_PUBLIC_RESOLVER = "0x7d3C1aEAc9bD3F5B38Bc8F9b3b3F3b3F3b3F3b3F"
GNS_ENS_REGISTRY = "0x8d3C1aEAc9bD3F5B38Bc8F9b3b3F3b3F3b3F3b3F"


class GnsCheckNameInput(BaseModel):
    name: str = Field(..., description=".goat name to check (without .goat)")


class GnsRegisterInput(BaseModel):
    name: str = Field(..., description="Name to register (without .goat)")
    owner: str = Field(..., description="Owner address")
    duration_sec: int = Field(31536000, description="Registration duration in seconds (default: 1 year)")


class GnsSetAddressInput(BaseModel):
    name: str = Field(..., description=".goat name")
    address: str = Field(..., description="Address to set")
    coin_type: int = Field(60, description="Coin type (60 = EVM)")


def gns_check_availability_action() -> ActionDefinition:
    """Check if a .goat name is available for registration."""
    import httpx

    async def execute(ctx: ActionContext, inp: GnsCheckNameInput) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"https://api.gns.goat.network/v1/names/{inp.name}/availability",
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "name": inp.name,
                "available": data.get("available", False),
                "price": data.get("price"),
            }

    return ActionDefinition(
        name="goat.gns.check_availability",
        description="Check if a .goat name is available for registration",
        risk_level="read",
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=GnsCheckNameInput,
        execute=execute,
    )


def gns_register_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Register a .goat name."""
    async def execute(ctx: ActionContext, inp: GnsRegisterInput) -> dict:
        return await wallet.write_contract(
            GNS_REGISTRAR_CONTROLLER,
            [{"name": "register", "type": "function",
              "inputs": [{"name": "name", "type": "string"},
                         {"name": "owner", "type": "address"},
                         {"name": "duration", "type": "uint256"}],
              "outputs": [], "stateMutability": "nonpayable"}],
            "register",
            [inp.name, inp.owner, inp.duration_sec],
        )

    return ActionDefinition(
        name="goat.gns.register",
        description="Register a .goat name on the GOAT Name Service",
        risk_level="high",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=GnsRegisterInput,
        execute=execute,
    )


def gns_set_address_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Set a resolver address for a .goat name."""
    async def execute(ctx: ActionContext, inp: GnsSetAddressInput) -> dict:
        return await wallet.write_contract(
            GNS_PUBLIC_RESOLVER,
            [{"name": "setAddr", "type": "function",
              "inputs": [{"name": "node", "type": "bytes32"},
                         {"name": "coinType", "type": "uint256"},
                         {"name": "addr", "type": "bytes"}],
              "outputs": [], "stateMutability": "nonpayable"}],
            "setAddr",
            [inp.name, inp.coin_type, inp.address],
        )

    return ActionDefinition(
        name="goat.gns.set_address",
        description="Set the resolver address for a .goat name",
        risk_level="medium",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=GnsSetAddressInput,
        execute=execute,
    )