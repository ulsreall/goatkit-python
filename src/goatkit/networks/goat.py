"""GOAT Network configuration — chain IDs, RPC endpoints, and token addresses."""

from dataclasses import dataclass
from typing import Literal


@dataclass
class GoatNetworkConfig:
    """Configuration for a GOAT Network instance."""

    key: Literal["goat-mainnet", "goat-testnet"]
    chain_id: int
    rpc_url: str
    explorer_url: str


# Lazy-loaded RPC URLs from env
def _rpc_url(net: str, default: str) -> str:
    import os
    return os.environ.get(f"GOAT_{net.upper()}_RPC_URL", default)


goat_networks: dict[str, GoatNetworkConfig] = {
    "goat-mainnet": GoatNetworkConfig(
        key="goat-mainnet",
        chain_id=2345,
        rpc_url=_rpc_url("mainnet", "https://rpc.goat.network"),
        explorer_url="https://explorer.goat.network",
    ),
    "goat-testnet": GoatNetworkConfig(
        key="goat-testnet",
        chain_id=48816,
        rpc_url=_rpc_url("testnet", "https://rpc.testnet3.goat.network"),
        explorer_url="https://explorer.testnet3.goat.network",
    ),
}


# Token addresses (GOAT Network predeploys)
TOKENS = {
    "WGBTC": {
        "symbol": "WGBTC",
        "address": "0xBC10000000000000000000000000000000000000",
        "name": "Wrapped GOAT BTC",
    },
    "GOAT": {
        "symbol": "GOAT",
        "address": "0xbC10000000000000000000000000000000000001",
        "name": "Goat Token",
    },
    "BRIDGE": {
        "symbol": "BRIDGE",
        "address": "0xBC10000000000000000000000000000000000003",
        "name": "Bridge",
    },
    "BITCOIN": {
        "symbol": "BITCOIN",
        "address": "0xbC10000000000000000000000000000000000005",
        "name": "Bitcoin Oracle",
    },
    "OKU_SWAP_ROUTER": {
        "symbol": "OKU_SWAP_ROUTER",
        "address": "0xaa52bB8110fE38D0d2d2AF0B85C3A3eE622CA455",
        "name": "OKU SwapRouter02",
    },
    "OKU_QUOTER": {
        "symbol": "OKU_QUOTER",
        "address": "0x5911cB3633e764939edc2d92b7e1ad375Bb57649",
        "name": "OKU QuoterV2",
    },
    "LZ_ENDPOINT": {
        "symbol": "LZ_ENDPOINT",
        "address": "0x6F475642a6e85809B1c36Fa62763669b1b48DD5B",
        "name": "LayerZero Endpoint V2",
    },
}


def resolve_token(symbol: str) -> dict:
    """Look up a token address by symbol."""
    upper = symbol.upper()
    if upper not in TOKENS:
        raise ValueError(f"Unknown token '{symbol}'. Known: {', '.join(TOKENS.keys())}")
    return TOKENS[upper]