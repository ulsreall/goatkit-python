#!/usr/bin/env python3
"""Minimal GOAT agent example — check balance, register a name.

Usage:
    export GOAT_PRIVATE_KEY=0x...
    python examples/minimal_agent.py
"""

import asyncio
import os

from goatkit.core import (
    PolicyEngine, PolicyConfig, ExecutionRuntime,
    ActionContext,
)
from goatkit.core.wallet import EvmWalletProvider, NoopWalletProvider
from goatkit.providers import ActionProvider
from goatkit.plugins import (
    wallet_balance_action,
    transfer_native_action,
    gns_check_availability_action,
)
from goatkit.networks import goat_networks


async def main():
    # --- Setup wallet ---
    pk = os.environ.get("GOAT_PRIVATE_KEY")
    if pk:
        network = goat_networks["goat-testnet"]
        wallet = EvmWalletProvider(pk, network.rpc_url, "goat-testnet")
        addr = await wallet.get_address()
        print(f"Wallet: {addr}")
        print(f"Chain ID: {await wallet.get_chain_id()}")
        print(f"Balance: {await wallet.get_balance()} wei")
    else:
        print("No GOAT_PRIVATE_KEY set — using NoopWalletProvider")
        wallet = NoopWalletProvider()

    # --- Setup policy + runtime ---
    policy = PolicyEngine(PolicyConfig(
        allowed_networks=["goat-testnet", "*"],
        max_risk_without_confirm="medium",
        write_enabled=True,
    ))
    runtime = ExecutionRuntime(policy)

    # --- Register actions ---
    provider = ActionProvider()
    provider.register(wallet_balance_action(wallet))
    provider.register(transfer_native_action(wallet))
    provider.register(gns_check_availability_action())

    print(f"\nRegistered {len(provider.list())} actions:")
    for a in provider.list():
        print(f"  • {a.name} [{a.risk_level}]")

    # --- Run balance check ---
    ctx = ActionContext(
        trace_id="demo-1",
        network="goat-testnet",
        caller="demo",
    )

    result = await runtime.run(
        provider.get("wallet.balance"),
        ctx,
        {},
    )

    if result.ok:
        print(f"\n✅ Balance check: {result.output}")
    else:
        print(f"\n❌ Failed: {result.error}")

    # --- Check GNS name availability ---
    gns_result = await runtime.run(
        provider.get("goat.gns.check_availability"),
        ctx,
        {"name": "my-agent"},
    )

    if gns_result.ok:
        print(f"✅ GNS check: {gns_result.output}")
    else:
        print(f"❌ GNS check failed: {gns_result.error}")

    # --- OpenAI tool format ---
    tools = provider.openai_tools()
    print(f"\nOpenAI tools exported: {len(tools)}")
    for t in tools:
        print(f"  • {t['function']['name']}")


if __name__ == "__main__":
    asyncio.run(main())