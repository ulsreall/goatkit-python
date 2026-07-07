#!/usr/bin/env python3
"""x402 payment flow example — create, sign, authorize.

Usage:
    export GOAT_X402_BASE_URL=https://api.goatx402.com
    export GOAT_X402_API_KEY=your_key
    python examples/x402_flow.py
"""

import asyncio
import os

from goatkit.core import (
    PolicyEngine, PolicyConfig, ExecutionRuntime,
    ActionContext,
)
from goatkit.providers import ActionProvider
from goatkit.plugins import (
    create_payment_action,
    payment_status_action,
    cancel_payment_action,
    HttpMerchantGateway,
)


async def main():
    # --- Setup merchant gateway ---
    base_url = os.environ.get("GOAT_X402_BASE_URL", "https://api.goatx402.com")
    api_key = os.environ.get("GOAT_X402_API_KEY")

    if not api_key:
        print("⚠️  No GOAT_X402_API_KEY set — using mock gateway for demo")
        print("Setting GOAT_X402_BASE_URL=mock enables the built-in mock")

    gateway = HttpMerchantGateway(base_url, api_key)

    # --- Setup policy + runtime ---
    policy = PolicyEngine(PolicyConfig(
        allowed_networks=["goat-mainnet", "goat-testnet"],
        max_risk_without_confirm="low",
        write_enabled=True,
    ))
    runtime = ExecutionRuntime(policy)

    # --- Register x402 actions ---
    provider = ActionProvider()
    provider.register(create_payment_action(gateway))
    provider.register(payment_status_action(gateway))
    provider.register(cancel_payment_action(gateway))

    print(f"Registered {len(provider.list())} x402 actions:")
    for a in provider.list():
        print(f"  • {a.name} [{a.risk_level}]")

    ctx = ActionContext(
        trace_id="x402-demo",
        network="goat-testnet",
        caller="demo",
    )

    # --- Create payment intent ---
    print("\n--- Creating payment intent ---")
    result = await runtime.run(
        provider.get("goat.x402.payment.create"),
        ctx,
        {
            "to": "0x721e885BE237Ef193807d7a912C201c6a53dA522",
            "asset": "GOAT",
            "amount": "1000000",
        },
    )

    if result.ok:
        print(f"✅ Payment created: {result.output}")
        payment_id = result.output.get("paymentId", "")

        # Check status
        status_result = await runtime.run(
            provider.get("goat.x402.payment.status"),
            ctx,
            {"payment_id": payment_id},
        )
        print(f"📊 Status: {status_result.output if status_result.ok else status_result.error}")
    else:
        print(f"❌ Failed: {result.error}")


if __name__ == "__main__":
    asyncio.run(main())