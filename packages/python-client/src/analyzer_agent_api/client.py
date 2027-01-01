"""Client for Analyzer Finance Agent API (x402 v2, MCP, and A2A)."""

from __future__ import annotations

import base64
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://analyzer.finance/api/v1/agent-sales"
DEFAULT_NETWORK = "eip155:8453"
SOLANA_NETWORK = "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp"
DEFAULT_SOLANA_RPC = "https://api.mainnet-beta.solana.com"
_SPL_TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
_ASSOCIATED_TOKEN_PROGRAM = "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"
_COMPUTE_BUDGET_PROGRAM = "ComputeBudget111111111111111111111111111111"
PERMIT2_ADDRESS = "0x000000000022D473030F116dDEE9F6B43aC78BA3"
X402_EXACT_PERMIT2_PROXY = "0x402085c248EeA27D92E8b30b2C58ed07f9E20001"
DEFAULT_MCP_VERSION = "2025-06-18"


class AnalyzerApiError(RuntimeError):
    """Raised when the Analyzer Finance API returns an unexpected HTTP status."""

    def __init__(self, status: int, body: Any, headers: dict[str, str] | None = None):
        self.status = status
        self.body = body
        self.headers = headers or {}
        super().__init__(f"Analyzer Finance API HTTP {status}: {body}")


def _header_get(headers: dict[str, str], name: str) -> str | None:
    target = name.lower()
    for key, value in headers.items():
        if key.lower() == target:
            return value
    return None


def _is_gateway_option(opt: dict[str, Any]) -> bool:
    extra = opt.get("extra") or {}
    return extra.get("name") == "GatewayWalletBatched" or extra.get("verifyingContract") is not None


def _select_evm_option(challenge: dict[str, Any], preferred_network: str, preferred_asset: str = "") -> dict[str, Any]:
    # Skip Circle Gateway nanopayment entries (extra.name == "GatewayWalletBatched"), which share
    # network/asset/amount with plain Arc USDC but require Gateway signing.
    accepts = [opt for opt in (challenge.get("accepts") or []) if not _is_gateway_option(opt)]
    asset_lc = preferred_asset.strip().lower()
    if asset_lc:
        for opt in accepts:
            if opt.get("network") == preferred_network and str(opt.get("asset", "")).lower() == asset_lc:
                return opt
    for opt in accepts:
        if opt.get("network") == preferred_network:
            return opt
    for opt in accepts:
        if str(opt.get("network", "")).startswith("eip155:"):
            return opt
    raise ValueError(f"No matching EVM payment option found in accepts: {accepts}")


def _sign_eip3009(private_key: str, accepted: dict[str, Any]) -> dict[str, Any]:
    try:
        from eth_account import Account
        from eth_account.messages import encode_typed_data
    except ImportError as exc:
        raise ImportError(
            "Install EVM signing support with: pip install 'analyzer-agent-api[evm]'"
        ) from exc

    payer = Account.from_key(private_key).address
    chain_id = int(str(accepted["network"]).split(":", 1)[1])
    extra = accepted.get("extra") or {}
    now = int(time.time())
    auth = {
        "from": payer,
        "to": accepted["payTo"],
        "value": str(accepted["amount"]),
        "validAfter": str(now - 30),
        "validBefore": str(now + 60),
        "nonce": "0x" + secrets.token_hex(32),
    }
    typed = encode_typed_data(
        domain_data={
            "name": extra.get("name", "USD Coin"),
            "version": extra.get("version", "2"),
            "chainId": chain_id,
            "verifyingContract": accepted["asset"],
        },
        message_types={
            "TransferWithAuthorization": [
                {"name": "from", "type": "address"},
                {"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"},
                {"name": "validAfter", "type": "uint256"},
                {"name": "validBefore", "type": "uint256"},
                {"name": "nonce", "type": "bytes32"},
            ]
        },
        message_data={
            "from": auth["from"],
            "to": auth["to"],
            "value": int(auth["value"]),
            "validAfter": int(auth["validAfter"]),
            "validBefore": int(auth["validBefore"]),
            "nonce": auth["nonce"],
        },
    )
    sig_hex = Account.sign_message(typed, private_key).signature.hex()
    return {
        "authorization": auth,
        "signature": sig_hex if sig_hex.startswith("0x") else "0x" + sig_hex,
    }


def _sign_permit2(private_key: str, accepted: dict[str, Any]) -> dict[str, Any]:
    try:
        from eth_account import Account
        from eth_account.messages import encode_typed_data
    except ImportError as exc:
        raise ImportError(
            "Install EVM signing support with: pip install 'analyzer-agent-api[evm]'"
        ) from exc

    payer = Account.from_key(private_key).address
    chain_id = int(str(accepted["network"]).split(":", 1)[1])
    now = int(time.time())
    nonce_int = int.from_bytes(secrets.token_bytes(32), "big")
    auth = {
        "from": payer,
        "permitted": {"token": accepted["asset"], "amount": str(accepted["amount"])},
        "spender": X402_EXACT_PERMIT2_PROXY,
        "nonce": str(nonce_int),
        "deadline": str(now + 60),
        "witness": {"to": accepted["payTo"], "validAfter": str(now - 30)},
    }
    typed = encode_typed_data(
        domain_data={
            "name": "Permit2",
            "chainId": chain_id,
            "verifyingContract": PERMIT2_ADDRESS,
        },
        message_types={
            "PermitWitnessTransferFrom": [
                {"name": "permitted", "type": "TokenPermissions"},
                {"name": "spender", "type": "address"},
                {"name": "nonce", "type": "uint256"},
                {"name": "deadline", "type": "uint256"},
                {"name": "witness", "type": "Witness"},
            ],
            "TokenPermissions": [
                {"name": "token", "type": "address"},
                {"name": "amount", "type": "uint256"},
            ],
            "Witness": [
                {"name": "to", "type": "address"},
                {"name": "validAfter", "type": "uint256"},
            ],
        },
        message_data={
            "permitted": {
                "token": accepted["asset"],
                "amount": int(accepted["amount"]),
            },
            "spender": X402_EXACT_PERMIT2_PROXY,
            "nonce": nonce_int,
            "deadline": now + 60,
            "witness": {"to": accepted["payTo"], "validAfter": now - 30},
        },
    )
    sig_hex = Account.sign_message(typed, private_key).signature.hex()
    return {
        "permit2Authorization": auth,
        "signature": sig_hex if sig_hex.startswith("0x") else "0x" + sig_hex,
    }


def build_evm_payment_signature(
    challenge: dict[str, Any],
    private_key: str,
    network: str = DEFAULT_NETWORK,
    asset: str = "",
) -> str:
    """Build a Base64 x402 v2 PAYMENT-SIGNATURE header for any supported EVM rail."""
    accepted = _select_evm_option(challenge, network, asset)
    if (accepted.get("extra") or {}).get("assetTransferMethod") == "permit2":
        signed_payload = _sign_permit2(private_key, accepted)
    else:
        signed_payload = _sign_eip3009(private_key, accepted)
    x402_payload: dict[str, Any] = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": signed_payload,
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    return base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()


def _is_solana_network(network: str | None) -> bool:
    return str(network or "").strip().lower().startswith("solana")


def _select_solana_option(challenge: dict[str, Any], preferred_network: str = SOLANA_NETWORK) -> dict[str, Any]:
    accepts = challenge.get("accepts") or []
    for opt in accepts:
        if opt.get("network") == preferred_network:
            return opt
    for opt in accepts:
        if str(opt.get("network", "")).startswith("solana:"):
            return opt
    raise ValueError(f"No Solana payment option found in accepts: {accepts}")


def _solana_recent_blockhash(rpc_url: str, timeout: float) -> str:
    req = urllib.request.Request(
        rpc_url,
        data=json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getLatestBlockhash",
            "params": [{"commitment": "finalized"}],
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["result"]["value"]["blockhash"]


def _sign_solana_transfer(private_key: str, accepted: dict[str, Any], rpc_url: str, timeout: float) -> dict[str, Any]:
    """Build the x402 "exact" Solana payload: a partially signed SPL TransferChecked transaction.

    The facilitator is the fee payer (``accepted["extra"]["feePayer"]``) and adds its own signature, so the
    paying wallet needs the token only and no SOL. The wallet signs one transfer of ``accepted["amount"]`` to
    the token account of ``accepted["payTo"]`` and nothing else.
    """
    try:
        from solders.hash import Hash
        from solders.instruction import AccountMeta, Instruction
        from solders.keypair import Keypair
        from solders.message import MessageV0, to_bytes_versioned
        from solders.pubkey import Pubkey
        from solders.signature import Signature
        from solders.transaction import VersionedTransaction
    except ImportError as exc:
        raise ImportError(
            "Install Solana signing support with: pip install 'analyzer-agent-api[solana]'"
        ) from exc

    keypair = Keypair.from_base58_string(private_key.strip())
    extra = accepted.get("extra") or {}
    if not extra.get("feePayer"):
        raise ValueError("The Solana payment option has no extra.feePayer")
    amount = int(accepted["amount"])
    if amount <= 0:
        raise ValueError("The Solana payment option has no positive amount")
    decimals = int(extra.get("decimals", 6))
    token_program = Pubkey.from_string(_SPL_TOKEN_PROGRAM)
    ata_program = Pubkey.from_string(_ASSOCIATED_TOKEN_PROGRAM)
    compute_budget = Pubkey.from_string(_COMPUTE_BUDGET_PROGRAM)
    fee_payer = Pubkey.from_string(extra["feePayer"])
    mint = Pubkey.from_string(accepted["asset"])
    recipient = Pubkey.from_string(accepted["payTo"])

    def token_account(owner: Pubkey) -> Pubkey:
        return Pubkey.find_program_address([bytes(owner), bytes(token_program), bytes(mint)], ata_program)[0]

    instructions = [
        # The compute budget that x402 facilitators expect: a limit of 20,000 units and a price of 1 micro-lamport.
        Instruction(compute_budget, bytes([2]) + (20_000).to_bytes(4, "little"), []),
        Instruction(compute_budget, bytes([3]) + (1).to_bytes(8, "little"), []),
        Instruction(
            token_program,
            bytes([12]) + amount.to_bytes(8, "little") + bytes([decimals]),
            [
                AccountMeta(token_account(keypair.pubkey()), is_signer=False, is_writable=True),
                AccountMeta(mint, is_signer=False, is_writable=False),
                AccountMeta(token_account(recipient), is_signer=False, is_writable=True),
                AccountMeta(keypair.pubkey(), is_signer=True, is_writable=False),
            ],
        ),
    ]
    message = MessageV0.try_compile(
        payer=fee_payer,
        instructions=instructions,
        address_lookup_table_accounts=[],
        recent_blockhash=Hash.from_string(_solana_recent_blockhash(rpc_url, timeout)),
    )
    buyer_signature = keypair.sign_message(to_bytes_versioned(message))
    # The first signature place belongs to the fee payer. The facilitator fills it in.
    transaction = VersionedTransaction.populate(message, [Signature.default(), buyer_signature])
    return {"transaction": base64.b64encode(bytes(transaction)).decode()}


def build_solana_payment_signature(
    challenge: dict[str, Any],
    private_key: str,
    network: str = SOLANA_NETWORK,
    rpc_url: str = "",
    timeout: float = 15.0,
) -> str:
    """Build a Base64 x402 v2 PAYMENT-SIGNATURE header for the Solana rail (SPL USDC, fee paid by the facilitator)."""
    accepted = _select_solana_option(challenge, network if str(network).startswith("solana:") else SOLANA_NETWORK)
    x402_payload: dict[str, Any] = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": _sign_solana_transfer(private_key, accepted, rpc_url or DEFAULT_SOLANA_RPC, timeout),
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    return base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()


def decode_payment_response(headers: dict[str, str]) -> dict[str, Any] | None:
    """The settlement that the PAYMENT-RESPONSE header of a paid answer reports, or None when there is none."""
    encoded = _header_get(headers, "PAYMENT-RESPONSE")
    if not encoded:
        return None
    try:
        parsed = json.loads(base64.b64decode(encoded.strip() + "=" * (-len(encoded.strip()) % 4)))
    except (ValueError, TypeError):
        return None
    return parsed if isinstance(parsed, dict) else None


class AnalyzerAgentClient:
    """Zero-dependency client for Analyzer Finance Agent API (x402 v2, MCP, A2A).

    Paid calls sign with ``evm_private_key`` on an EVM network, or with ``solana_private_key`` when ``network``
    is the Solana network (``SOLANA_NETWORK``, or the short name "solana").
    """

    def __init__(
        self,
        *,
        base_url: str = DEFAULT_BASE_URL,
        api_key: str | None = None,
        credit_token: str | None = None,
        evm_private_key: str | None = None,
        solana_private_key: str | None = None,
        solana_rpc_url: str | None = None,
        network: str = DEFAULT_NETWORK,
        asset: str = "",
        timeout: float = 30.0,
        mcp_protocol_version: str = DEFAULT_MCP_VERSION,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key if api_key is not None else os.getenv("ANALYZER_API_KEY", "").strip()
        # Prepaid credit token (act_...). When set, paid calls are charged to the balance: no wallet needed.
        self.credit_token = (
            credit_token if credit_token is not None else os.getenv("ANALYZER_CREDIT_TOKEN", "").strip()
        )
        self.evm_private_key = (
            evm_private_key
            if evm_private_key is not None
            else (os.getenv("EVM_PRIVATE_KEY") or os.getenv("BASE_PRIVATE_KEY") or "").strip()
        )
        # Base58 text of the 64-byte Solana keypair. Used only when the payment network is Solana.
        self.solana_private_key = (
            solana_private_key if solana_private_key is not None else os.getenv("SOLANA_PRIVATE_KEY", "").strip()
        )
        self.solana_rpc_url = (
            solana_rpc_url if solana_rpc_url is not None else os.getenv("SOLANA_RPC_URL", "").strip()
        ) or DEFAULT_SOLANA_RPC
        self.network = SOLANA_NETWORK if str(network).strip().lower() in ("solana", "sol") else network
        self.asset = asset
        self.timeout = timeout
        self.mcp_protocol_version = mcp_protocol_version
        # The settlement of the last paid call (network, transaction, payer), from its PAYMENT-RESPONSE header.
        self.last_payment: dict[str, Any] | None = None

    def request_json(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], Any]:
        req_headers = {
            "Accept": "application/json",
            "User-Agent": "analyzer-agent-api/1.6.1",
        }
        if self.api_key:
            req_headers["X-API-Key"] = self.api_key
        if self.credit_token:
            req_headers["X-Credit-Token"] = self.credit_token
        if body is not None:
            req_headers["Content-Type"] = "application/json"
        if headers:
            req_headers.update(headers)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.base_url + path, data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                parsed = json.loads(raw) if raw.strip() else None
                return resp.status, dict(resp.headers), parsed
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw) if raw.strip() else None
            except ValueError:
                parsed = raw
            return err.code, dict(err.headers), parsed

    def catalog(self) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", "/catalog")
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def terms(self) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", "/terms")
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def samples(self) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", "/samples")
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def get_sample(self, sample_id: str) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", f"/samples/{urllib.parse.quote(sample_id, safe='')}")
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def credit_balance(self) -> dict[str, Any]:
        """Balance and expiry of the prepaid credit account that credit_token names (free)."""
        st, hdrs, data = self.request_json("GET", "/credits/balance")
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def preflight(self, product_input: dict[str, Any]) -> dict[str, Any]:
        st, hdrs, data = self.request_json("POST", "/preflight", {"product_input": product_input})
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def strategy_preflight(self, product_input: dict[str, Any], order_token: str | None = None) -> dict[str, Any]:
        extra = {"X-Order-Token": order_token} if order_token else None
        st, hdrs, data = self.request_json("POST", "/strategy-preflight", {"product_input": product_input}, extra)
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def _pay_x402_post(
        self,
        path: str,
        body: dict[str, Any],
        *,
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        headers = dict(extra_headers or {})
        self.last_payment = None
        if payment_signature:
            headers["PAYMENT-SIGNATURE"] = payment_signature
            st, hdrs, data = self.request_json("POST", path, body, headers)
            if st not in (200, 202):
                raise AnalyzerApiError(st, data, hdrs)
            self.last_payment = decode_payment_response(hdrs)
            return data

        st, hdrs, data = self.request_json("POST", path, body, headers)
        if st in (200, 202) and self.credit_token:
            return data  # Paid from the prepaid credit balance.
        if st != 402:
            raise AnalyzerApiError(st, data, hdrs)

        wanted_network = network or self.network
        if str(wanted_network).strip().lower() in ("solana", "sol"):
            wanted_network = SOLANA_NETWORK
        on_solana = _is_solana_network(wanted_network)
        if on_solana:
            key = (self.solana_private_key or "").strip()
            if not key:
                raise ValueError("Pass payment_signature or configure solana_private_key / SOLANA_PRIVATE_KEY.")
        else:
            key = (evm_private_key or self.evm_private_key or "").strip()
            if not key:
                raise ValueError("Pass payment_signature or configure evm_private_key / EVM_PRIVATE_KEY.")

        pr_b64 = _header_get(hdrs, "PAYMENT-REQUIRED")
        if not pr_b64:
            raise AnalyzerApiError(st, data, hdrs)
        challenge = json.loads(base64.b64decode(pr_b64))
        if on_solana:
            sig_header = build_solana_payment_signature(
                challenge, key, network=wanted_network, rpc_url=self.solana_rpc_url, timeout=self.timeout,
            )
        else:
            sig_header = build_evm_payment_signature(
                challenge,
                key,
                network=wanted_network,
                asset=asset if asset is not None else self.asset,
            )
        headers["PAYMENT-SIGNATURE"] = sig_header
        st2, hdrs2, data2 = self.request_json("POST", path, body, headers)
        if st2 not in (200, 202):
            raise AnalyzerApiError(st2, data2, hdrs2)
        self.last_payment = decode_payment_response(hdrs2)
        return data2

    def buy_product(
        self,
        slug: str,
        params: dict[str, Any] | None = None,
        *,
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        """Buy any instant product by the last part of its route, for example "lend-vaults" or "address-risk".

        ``GET /products`` lists every product with its slug and its inputs. Example:
        ``client.buy_product("lend-vaults", {"chain": "solana", "asset": "USDC"})``.
        """
        clean = urllib.parse.quote(str(slug).strip().strip("/"), safe="-")
        return self._pay_x402_post(
            f"/x402/{clean}",
            dict(params or {}),
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
        )

    def buy_snapshot(
        self,
        *,
        symbol: str,
        timeframe: str = "1h",
        market: str = "binance_futures",
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "product": "snapshot",
            "market": market,
            "symbol": symbol,
            "timeframe": timeframe,
        }
        return self._pay_x402_post(
            "/x402/snapshot",
            payload,
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
        )

    def buy_derivatives(
        self,
        *,
        symbol: str | None = None,
        mode: str | None = None,
        limit: int = 20,
        market: str = "cross_venue_perps",
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "product": "derivatives",
            "market": market,
            "limit": limit,
        }
        if symbol is not None:
            payload["symbol"] = symbol
        if mode is not None:
            payload["mode"] = mode
        return self._pay_x402_post(
            "/x402/derivatives",
            payload,
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
        )

    def buy_signal(
        self,
        *,
        timeframe: str,
        symbol: str | None = None,
        pattern_id: str | None = None,
        pattern_expression: str | None = None,
        market: str = "binance_futures",
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"product": "signal", "market": market, "timeframe": timeframe}
        if symbol is not None:
            payload["symbol"] = symbol
        if pattern_id is not None:
            payload["pattern_id"] = pattern_id
        if pattern_expression is not None:
            payload["pattern_expression"] = pattern_expression
        return self._pay_x402_post(
            "/x402/signal",
            payload,
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
        )

    def buy_backtest(
        self,
        backtest_input: dict[str, Any],
        *,
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        payload = {"product": "backtest", **backtest_input}
        return self._pay_x402_post(
            "/x402/backtest",
            payload,
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
        )

    def buy_optimization(
        self,
        optimization_input: dict[str, Any],
        *,
        source_order_token: str | None = None,
        payment_signature: str | None = None,
        evm_private_key: str | None = None,
        network: str | None = None,
        asset: str | None = None,
    ) -> dict[str, Any]:
        payload = {"product": "optimization", **optimization_input}
        extra = {"X-Order-Token": source_order_token} if source_order_token else None
        return self._pay_x402_post(
            "/x402/optimization",
            payload,
            payment_signature=payment_signature,
            evm_private_key=evm_private_key,
            network=network,
            asset=asset,
            extra_headers=extra,
        )

    def get_order(self, order_id: str, order_token: str) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", f"/orders/{order_id}", headers={"X-Order-Token": order_token})
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def get_result(self, order_id: str, order_token: str) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", f"/orders/{order_id}/result", headers={"X-Order-Token": order_token})
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def get_receipt(self, order_id: str, order_token: str) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", f"/orders/{order_id}/receipt", headers={"X-Order-Token": order_token})
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def get_outcome(self, order_id: str, order_token: str) -> dict[str, Any]:
        st, hdrs, data = self.request_json("GET", f"/orders/{order_id}/outcome", headers={"X-Order-Token": order_token})
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def wait_for_result(self, order_id: str, order_token: str, *, poll_timeout: float = 600.0) -> dict[str, Any]:
        deadline = time.monotonic() + poll_timeout
        while True:
            info = self.get_order(order_id, order_token)
            state = info.get("state")
            if state == "DELIVERED":
                return self.get_result(order_id, order_token)
            if state in ("DELIVERY_FAILED", "FAILED_CONFIRMED", "CANCELLED", "EXPIRED"):
                raise RuntimeError(f"Order {order_id} ended in {state}: {info.get('reason')}")
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timed out waiting for order {order_id} (last state: {state})")
            time.sleep(max(3, int(info.get("retry_after_seconds", 5))))

    def mcp_rpc(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        req_id: int | str | None = 1,
        extra_headers: dict[str, str] | None = None,
    ) -> dict[str, Any] | None:
        body: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if req_id is not None:
            body["id"] = req_id
        if params is not None:
            body["params"] = params
        headers = {"MCP-Protocol-Version": self.mcp_protocol_version, **(extra_headers or {})}
        st, hdrs, data = self.request_json("POST", "/mcp", body, headers)
        if st not in (200, 202):
            raise AnalyzerApiError(st, data, hdrs)
        return data

    def mcp_list_tools(self) -> list[dict[str, Any]]:
        res = self.mcp_rpc("tools/list", req_id=1) or {}
        return (res.get("result") or {}).get("tools") or []

    def mcp_call_tool(
        self,
        name: str,
        arguments: dict[str, Any] | None = None,
        *,
        payment_signature: str | None = None,
        order_token: str | None = None,
    ) -> dict[str, Any] | None:
        extra: dict[str, str] = {}
        if payment_signature:
            extra["PAYMENT-SIGNATURE"] = payment_signature
        if order_token:
            extra["X-Order-Token"] = order_token
        return self.mcp_rpc("tools/call", {"name": name, "arguments": arguments or {}}, extra_headers=extra)

    def a2a_send(self, data_or_text: dict[str, Any] | str, *, version: str = "1.0", req_id: int | str = 1) -> dict[str, Any]:
        is_v1 = version == "1.0"
        if isinstance(data_or_text, str):
            part = {"text": data_or_text} if is_v1 else {"kind": "text", "text": data_or_text}
        else:
            part = {"data": data_or_text} if is_v1 else {"kind": "data", "data": data_or_text}
        body = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": "SendMessage" if is_v1 else "message/send",
            "params": {
                "message": {
                    "messageId": f"msg-{int(time.time() * 1000)}",
                    "role": "ROLE_USER" if is_v1 else "user",
                    "parts": [part],
                }
            },
        }
        headers = {"A2A-Version": "1.0"} if is_v1 else None
        st, hdrs, data = self.request_json("POST", "/a2a", body, headers)
        if st != 200:
            raise AnalyzerApiError(st, data, hdrs)
        return data
