"""Wallet provider abstraction for goatkit-python.

Supports EVM wallets (via web3.py) and Noop wallet for testing.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class WalletCallOptions:
    """Options for wallet calls."""
    signal: Any | None = None


class WalletProvider(ABC):
    """Abstract wallet provider interface."""

    @abstractmethod
    async def get_address(self) -> str:
        ...

    @abstractmethod
    async def get_network(self) -> str:
        ...

    @abstractmethod
    async def get_chain_id(self) -> int:
        ...

    @abstractmethod
    async def get_balance(self, address: str | None = None) -> str:
        ...

    @abstractmethod
    async def transfer_native(self, to: str, amount_wei: str, options: WalletCallOptions | None = None) -> dict:
        ...


class EvmWalletProvider(WalletProvider):
    """EVM wallet provider using web3.py."""

    def __init__(
        self,
        private_key: str,
        rpc_url: str,
        network_name: str = "goat-testnet",
    ):
        from web3 import Web3

        self._w3 = Web3(Web3.HTTPProvider(rpc_url))
        self._account = self._w3.eth.account.from_key(private_key)
        self._network_name = network_name

    async def get_address(self) -> str:
        return self._account.address

    async def get_network(self) -> str:
        return self._network_name

    async def get_chain_id(self) -> int:
        return self._w3.eth.chain_id

    async def get_balance(self, address: str | None = None) -> str:
        addr = address or self._account.address
        balance = self._w3.eth.get_balance(addr)
        return str(balance)

    async def get_erc20_balance(self, token_address: str, owner: str | None = None) -> str:
        addr = owner or self._account.address
        erc20_abi = [
            {"constant": True, "inputs": [{"name": "_owner", "type": "address"}],
             "name": "balanceOf", "outputs": [{"name": "", "type": "uint256"}],
             "type": "function"},
        ]
        contract = self._w3.eth.contract(address=self._w3.to_checksum_address(token_address), abi=erc20_abi)
        balance = contract.functions.balanceOf(addr).call()
        return str(balance)

    async def transfer_native(self, to: str, amount_wei: str, options: WalletCallOptions | None = None) -> dict:
        tx = {
            "to": to,
            "value": int(amount_wei),
            "gas": 21000,
            "gasPrice": self._w3.eth.gas_price,
            "nonce": self._w3.eth.get_transaction_count(self._account.address),
            "chainId": self._w3.eth.chain_id,
        }
        signed = self._account.sign_transaction(tx)
        tx_hash = self._w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self._w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"tx_hash": receipt["transactionHash"].hex()}

    async def transfer_erc20(self, token_address: str, to: str, amount: str, options: WalletCallOptions | None = None) -> dict:
        erc20_abi = [
            {"constant": False, "inputs": [{"name": "_to", "type": "address"}, {"name": "_value", "type": "uint256"}],
             "name": "transfer", "outputs": [{"name": "", "type": "bool"}], "type": "function"},
        ]
        contract = self._w3.eth.contract(address=self._w3.to_checksum_address(token_address), abi=erc20_abi)
        tx = contract.functions.transfer(self._w3.to_checksum_address(to), int(amount)).build_transaction({
            "from": self._account.address,
            "nonce": self._w3.eth.get_transaction_count(self._account.address),
            "gas": 100000,
            "gasPrice": self._w3.eth.gas_price,
            "chainId": self._w3.eth.chain_id,
        })
        signed = self._account.sign_transaction(tx)
        tx_hash = self._w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self._w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"tx_hash": receipt["transactionHash"].hex()}

    async def approve_erc20(self, token_address: str, spender: str, amount: str, options: WalletCallOptions | None = None) -> dict:
        erc20_abi = [
            {"constant": False, "inputs": [{"name": "_spender", "type": "address"}, {"name": "_value", "type": "uint256"}],
             "name": "approve", "outputs": [{"name": "", "type": "bool"}], "type": "function"},
        ]
        contract = self._w3.eth.contract(address=self._w3.to_checksum_address(token_address), abi=erc20_abi)
        tx = contract.functions.approve(self._w3.to_checksum_address(spender), int(amount)).build_transaction({
            "from": self._account.address,
            "nonce": self._w3.eth.get_transaction_count(self._account.address),
            "gas": 100000,
            "gasPrice": self._w3.eth.gas_price,
            "chainId": self._w3.eth.chain_id,
        })
        signed = self._account.sign_transaction(tx)
        tx_hash = self._w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self._w3.eth.wait_for_transaction_receipt(tx_hash)
        return {"tx_hash": receipt["transactionHash"].hex()}


class NoopWalletProvider(WalletProvider):
    """No-op wallet for testing/dry-run."""

    async def get_address(self) -> str:
        return "0x0000000000000000000000000000000000000000"

    async def get_network(self) -> str:
        return "noop"

    async def get_chain_id(self) -> int:
        return 0

    async def get_balance(self, address: str | None = None) -> str:
        return "0"

    async def transfer_native(self, to: str, amount_wei: str, options: WalletCallOptions | None = None) -> dict:
        return {"tx_hash": "0x0000000000000000000000000000000000000000000000000000000000000000"}