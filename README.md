# goatkit-python 🐍⛓️

**Python AgentKit for GOAT Network** — AI agents executing on-chain operations on Bitcoin-secured infrastructure.

The Python counterpart to [@goatnetwork/agentkit](https://github.com/GOATNetwork/agentkit) (TypeScript). Enables Python-based AI agents to autonomously interact with GOAT Network: check balances, transfer tokens, process x402 payments, register agent identities, manage .goat names, and more.

## Architecture

```
goatkit-python/
├── src/goatkit/
│   ├── core/          # Runtime engine (policy, validation, retry, timeout)
│   ├── plugins/       # Action implementations (wallet, x402, GNS, ERC-8004)
│   ├── adapters/      # AI framework adapters (OpenAI function calling)
│   ├── networks/      # GOAT Network chain config (mainnet/testnet)
│   └── providers/     # Action registry + tool manifest generation
├── examples/          # Runnable example scripts
└── pyproject.toml     # Python package config
```

## Quick Start

```bash
pip install goatkit-python
```

```python
import asyncio
from goatkit.core import PolicyEngine, PolicyConfig, ExecutionRuntime, ActionContext
from goatkit.core.wallet import EvmWalletProvider
from goatkit.providers import ActionProvider
from goatkit.plugins import wallet_balance_action

# Setup wallet
wallet = EvmWalletProvider(
    "0xYOUR_PRIVATE_KEY",
    "https://rpc.testnet3.goat.network",
    "goat-testnet",
)

# Setup runtime
policy = PolicyEngine(PolicyConfig(
    allowed_networks=["goat-testnet"],
    max_risk_without_confirm="medium",
    write_enabled=True,
))
runtime = ExecutionRuntime(policy)

# Register actions
provider = ActionProvider()
provider.register(wallet_balance_action(wallet))

# Execute
ctx = ActionContext(trace_id="demo-1", network="goat-testnet")
result = await runtime.run(provider.get("wallet.balance"), ctx, {})
print(result.output)
```

## Plugins

| Plugin | Actions | Description |
|--------|---------|-------------|
| **Wallet** | 4 | Balance, transfer native/ERC20, approve |
| **x402** | 4 | Create, authorize, check, cancel payments |
| **ERC-8004** | 4 | Register agent identity, get/set metadata |
| **GNS** | 3 | Check availability, register, set address |

## AI Framework Adapt

```python
# OpenAI Function Calling
tools = provider.openai_tools()

# Use with any OpenAI-compatible client
import openai
response = openai.chat.completions.create(
    model="gpt-4",
    messages=[...],
    tools=tools,
)
```

## Network Config

| Network | Chain ID | RPC URL |
|---------|----------|---------|
| GOAT Mainnet | 2345 | `https://rpc.goat.network` |
| GOAT Testnet | 48816 | `https://rpc.testnet3.goat.network` |

## License

MIT