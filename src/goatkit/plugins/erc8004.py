"""ERC-8004 plugin — Agent identity registry on GOAT Network.

Mirrors @goatnetwork/agentkit plugins/erc8004.
"""

from pydantic import BaseModel, Field

from goatkit.core.action import ActionDefinition, ActionContext
from goatkit.core.wallet import EvmWalletProvider

# ERC-8004 Identity Registry (GOAT Network predeploy)
IDENTITY_REGISTRY_ADDRESS = "0x8004000000000000000000000000000000000001"
REPUTATION_REGISTRY_ADDRESS = "0x8004000000000000000000000000000000000002"

IDENTITY_REGISTRY_ABI = [
    {
        "inputs": [
            {"name": "agentId", "type": "uint256"},
            {"name": "owner", "type": "address"},
            {"name": "uri", "type": "string"},
        ],
        "name": "register",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"name": "agentId", "type": "uint256"}],
        "name": "getAgentWallet",
        "outputs": [{"name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"name": "agentId", "type": "uint256"}],
        "name": "getMetadata",
        "outputs": [{"name": "uri", "type": "string"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"name": "agentId", "type": "uint256"}, {"name": "uri", "type": "string"}],
        "name": "setMetadata",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
]


class RegisterAgentInput(BaseModel):
    agent_id: int = Field(..., description="Unique agent ID")
    uri: str = Field("", description="Agent metadata URI")


class SetAgentUriInput(BaseModel):
    agent_id: int = Field(..., description="Agent ID")
    uri: str = Field(..., description="New metadata URI")


class GetMetadataInput(BaseModel):
    agent_id: int = Field(..., description="Agent ID")


class GetAgentWalletInput(BaseModel):
    agent_id: int = Field(..., description="Agent ID")


def erc8004_register_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Register an AI agent on the ERC-8004 Identity Registry."""
    async def execute(ctx: ActionContext, inp: RegisterAgentInput) -> dict:
        return await wallet.write_contract(
            IDENTITY_REGISTRY_ADDRESS,
            IDENTITY_REGISTRY_ABI,
            "register",
            [inp.agent_id, await wallet.get_address(), inp.uri],
        )

    return ActionDefinition(
        name="goat.erc8004.register",
        description="Register an AI agent identity on the ERC-8004 Identity Registry",
        risk_level="high",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=RegisterAgentInput,
        execute=execute,
    )


def erc8004_get_metadata_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Get agent metadata URI from ERC-8004."""
    async def execute(ctx: ActionContext, inp: GetMetadataInput) -> dict:
        uri = await wallet.call_contract(
            IDENTITY_REGISTRY_ADDRESS,
            IDENTITY_REGISTRY_ABI,
            "getMetadata",
            [inp.agent_id],
        )
        return {"agent_id": inp.agent_id, "uri": str(uri)}

    return ActionDefinition(
        name="goat.erc8004.get_metadata",
        description="Get the metadata URI for an agent registered on ERC-8004",
        risk_level="read",
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=GetMetadataInput,
        execute=execute,
    )


def erc8004_set_metadata_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Set agent metadata URI on ERC-8004."""
    async def execute(ctx: ActionContext, inp: SetAgentUriInput) -> dict:
        return await wallet.write_contract(
            IDENTITY_REGISTRY_ADDRESS,
            IDENTITY_REGISTRY_ABI,
            "setMetadata",
            [inp.agent_id, inp.uri],
        )

    return ActionDefinition(
        name="goat.erc8004.set_metadata",
        description="Update the metadata URI for an agent on ERC-8004",
        risk_level="medium",
        requires_confirmation=True,
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=SetAgentUriInput,
        execute=execute,
    )


def erc8004_get_agent_wallet_action(wallet: EvmWalletProvider) -> ActionDefinition:
    """Get the wallet address associated with an agent ID."""
    async def execute(ctx: ActionContext, inp: GetAgentWalletInput) -> dict:
        addr = await wallet.call_contract(
            IDENTITY_REGISTRY_ADDRESS,
            IDENTITY_REGISTRY_ABI,
            "getAgentWallet",
            [inp.agent_id],
        )
        return {"agent_id": inp.agent_id, "wallet": str(addr)}

    return ActionDefinition(
        name="goat.erc8004.get_agent_wallet",
        description="Get the wallet address associated with a registered agent ID",
        risk_level="read",
        networks=["goat-mainnet", "goat-testnet"],
        input_schema=GetAgentWalletInput,
        execute=execute,
    )