"""Arbitrum Open House Sao Paulo 2027 reference agent: Robinhood Chain (USDG) & Arbitrum One (USDC).

Zero signup, zero API key, zero custody.
Workflow:
    1. Free discovery (/catalog, /samples, /strategy-preflight).
    2. Optional read-only on-chain check against AnalyzerBacktestProofRegistry (--registry 0x...).
    3. Optional gasless EIP-3009 x402 purchases (--pay, guarded by --max-usd):
       - Token Scam-Risk Check ($0.02)
       - Morpho Vault Finder ($0.01)
       - 1-day BTC/USDT 1h strategy backtest ($0.02) + polling to DELIVERED
    4. Optional permissionless on-chain receipt anchor via anchorReceipt() (--anchor-receipt, requires web3).

Install:
    pip install eth-account
    # Optional (only for --anchor-receipt on-chain write):
    pip install web3

Usage:
    # Free dry-run on Robinhood Chain Paxos USDG ($0.00 spent):
    python examples/openhouse_arbitrum_robinhood_agent.py --chain robinhood

    # Free dry-run on Arbitrum One USDC + verify official proofs on-chain:
    python examples/openhouse_arbitrum_robinhood_agent.py --chain arbitrum --registry 0xYOUR_REGISTRY

    # Live paid run ($0.05 total, gasless EIP-3009 USDG on Robinhood Chain):
    EVM_PRIVATE_KEY=0x... python examples/openhouse_arbitrum_robinhood_agent.py --chain robinhood --pay --max-usd 0.10

    # Live paid run + anchor delivered backtest SHA-256 on-chain:
    EVM_PRIVATE_KEY=0x... python examples/openhouse_arbitrum_robinhood_agent.py --chain arbitrum --pay --registry 0xYOUR_REGISTRY --anchor-receipt
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

# Allow running from either repository root or examples/
_EXAMPLES_DIR = str(Path(__file__).resolve().parent)
if _EXAMPLES_DIR not in sys.path:
    sys.path.insert(0, _EXAMPLES_DIR)

from signal_x402 import request_json, select_evm_option, sign_evm_payment  # noqa: E402

OFFICIAL_BACKTEST_SAMPLE_SHA256 = (
    "0x3b7434975d23df456828cf5f284a90b5bbe09e598220ae45c7294fb884ee0274"
)

CHAINS: dict[str, dict[str, Any]] = {
    "robinhood": {
        "name": "Robinhood Chain",
        "network": "eip155:4663",
        "chain_id": 4663,
        "asset_symbol": "USDG",
        "asset": "0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168",
        "rpc": "https://rpc.mainnet.chain.robinhood.com",
        "explorer": "https://robinhoodchain.blockscout.com",
        "registry": "0x615a643c712F5E1f45424273A5df98BF4e88fA13",
        "erc8004_id": 27075,
    },
    "arbitrum": {
        "name": "Arbitrum One",
        "network": "eip155:42161",
        "chain_id": 42161,
        "asset_symbol": "USDC",
        "asset": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
        "rpc": "https://arb1.arbitrum.io/rpc",
        "explorer": "https://arbiscan.io",
        "registry": "0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2",
        "erc8004_id": 1733,
    },
}

BACKTEST_REQUEST: dict[str, Any] = {
    "symbol": "BTC/USDT",
    "timeframe": "1h",
    "pattern_expression": "RSI Oversold",
    "days": 1,
}

ANCHOR_ABI = [
    {
        "inputs": [
            {"internalType": "bytes32", "name": "reportSha256", "type": "bytes32"},
            {"internalType": "bytes32", "name": "orderHash", "type": "bytes32"},
            {"internalType": "string", "name": "product", "type": "string"},
        ],
        "name": "anchorReceipt",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [
            {"internalType": "address", "name": "account", "type": "address"},
            {"internalType": "bytes32", "name": "reportSha256", "type": "bytes32"},
        ],
        "name": "verifyUserReceipt",
        "outputs": [
            {"internalType": "bool", "name": "exists", "type": "bool"},
            {"internalType": "bytes32", "name": "orderHash", "type": "bytes32"},
            {"internalType": "uint64", "name": "anchoredAt", "type": "uint64"},
            {"internalType": "string", "name": "product", "type": "string"},
        ],
        "stateMutability": "view",
        "type": "function",
    },
]


def _rpc_eth_call(rpc_url: str, to: str, data: str) -> str:
    payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "eth_call",
            "params": [{"to": to, "data": data}, "latest"],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        rpc_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    if result.get("error"):
        raise RuntimeError(f"RPC error: {result['error']}")
    return str(result.get("result") or "0x")


def verify_official_proof_rpc(rpc_url: str, registry: str, report_sha256: str) -> dict[str, Any]:
    """Read verifyOfficialProof(bytes32) using raw JSON-RPC (no web3 dependency)."""
    from eth_utils import keccak

    selector = keccak(text="verifyOfficialProof(bytes32)")[:4].hex()
    word = report_sha256.lower().removeprefix("0x").rjust(64, "0")
    raw_hex = _rpc_eth_call(rpc_url, registry, "0x" + selector + word).removeprefix("0x")
    if len(raw_hex) < 64:
        return {"exists": False, "raw_len": len(raw_hex)}
    exists = int(raw_hex[:64], 16) == 1
    return {"exists": exists, "registry": registry, "report_sha256": report_sha256}


def _decode_challenge(headers: dict[str, str]) -> dict[str, Any]:
    raw = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    if not raw:
        raise SystemExit("Expected PAYMENT-REQUIRED header in HTTP 402 response.")
    return json.loads(base64.b64decode(raw))


def _pay_x402(
    private_key: str,
    cfg: dict[str, Any],
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
    *,
    remaining_budget_usd: float,
) -> tuple[int, dict[str, Any], float]:
    status, headers, resp_body = request_json(method, path, body)
    if status != 402:
        raise SystemExit(f"{method} {path}: expected 402, got HTTP {status}: {resp_body}")
    challenge = _decode_challenge(headers)
    accepted = select_evm_option(challenge, cfg["network"], cfg["asset"])
    price_usd = int(accepted["amount"]) / 1_000_000
    if price_usd > remaining_budget_usd + 1e-9:
        raise SystemExit(
            f"Refusing {path}: price ${price_usd:.4f} exceeds remaining budget ${remaining_budget_usd:.4f}"
        )
    envelope: dict[str, Any] = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": sign_evm_payment(private_key, accepted),
    }
    if challenge.get("extensions"):
        envelope["extensions"] = challenge["extensions"]
    sig_hdr = base64.b64encode(json.dumps(envelope, separators=(",", ":")).encode()).decode()
    status2, headers2, paid_body = request_json(
        method, path, body, {"PAYMENT-SIGNATURE": sig_hdr}
    )
    pay_resp_raw = headers2.get("PAYMENT-RESPONSE") or headers2.get("payment-response")
    tx_hash = None
    if pay_resp_raw:
        try:
            tx_hash = json.loads(base64.b64decode(pay_resp_raw)).get("transaction")
        except Exception:
            tx_hash = None
    if isinstance(paid_body, dict) and tx_hash:
        paid_body.setdefault("settlement_tx", tx_hash)
    return status2, paid_body if isinstance(paid_body, dict) else {"raw": paid_body}, price_usd


def _digest_bytes32(receipt: dict[str, Any], result: dict[str, Any]) -> tuple[bytes, str]:
    for val in (
        receipt.get("result_digest"),
        receipt.get("fingerprint"),
        result.get("fingerprint"),
        result.get("digest"),
    ):
        if isinstance(val, str):
            h = val.strip().lower().removeprefix("0x")
            if len(h) == 64:
                return bytes.fromhex(h), "0x" + h
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("utf-8")
    h = hashlib.sha256(canonical).hexdigest()
    return bytes.fromhex(h), "0x" + h


def _anchor_onchain(
    rpc_url: str,
    chain_id: int,
    registry_addr: str,
    private_key: str,
    order_id: str,
    report_bytes: bytes,
) -> dict[str, Any]:
    try:
        from eth_account import Account
        from web3 import Web3
    except ImportError as exc:
        raise SystemExit("Install web3 to use --anchor-receipt: pip install web3") from exc

    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 20}))
    payer = Account.from_key(private_key).address
    reg = w3.eth.contract(address=Web3.to_checksum_address(registry_addr), abi=ANCHOR_ABI)
    order_hash = bytes(Web3.keccak(text=order_id))
    exists, _, _, _ = reg.functions.verifyUserReceipt(payer, report_bytes).call()
    if exists:
        return {"already_anchored": True, "verified": True}

    tx = reg.functions.anchorReceipt(report_bytes, order_hash, "backtest").build_transaction(
        {
            "from": payer,
            "chainId": chain_id,
            "nonce": w3.eth.get_transaction_count(payer, "pending"),
            "gasPrice": max(int(w3.eth.gas_price * 1.25), 20_000_000),
        }
    )
    tx["gas"] = int(w3.eth.estimate_gas(tx) * 1.25)
    signed = Account.sign_transaction(tx, private_key)
    raw = getattr(signed, "raw_transaction", None) or getattr(signed, "rawTransaction")
    tx_hash = w3.eth.send_raw_transaction(raw)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
    ok, _, anchored_at, product = reg.functions.verifyUserReceipt(payer, report_bytes).call()
    tx_hex = tx_hash.hex()
    return {
        "tx_hash": tx_hex if tx_hex.startswith("0x") else "0x" + tx_hex,
        "block": int(receipt.blockNumber),
        "verified": bool(ok),
        "anchored_at": int(anchored_at),
        "product": product,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Arbitrum Open House Sao Paulo 2027 agent (Robinhood Chain USDG & Arbitrum One USDC)"
    )
    parser.add_argument("--chain", choices=sorted(CHAINS.keys()), default="robinhood")
    parser.add_argument("--pay", action="store_true", help="Execute live gasless EIP-3009 x402 purchases.")
    parser.add_argument("--max-usd", type=float, default=0.25, help="Maximum total USD allowed for --pay.")
    parser.add_argument("--registry", default="", help="Optional AnalyzerBacktestProofRegistry address.")
    parser.add_argument(
        "--anchor-receipt",
        action="store_true",
        help="Anchor delivered backtest SHA-256 on-chain via anchorReceipt() (requires --pay, --registry, web3).",
    )
    args = parser.parse_args()

    cfg = CHAINS[args.chain]
    token_sec_path = "/x402/token-security?" + urllib.parse.urlencode(
        {"chain": args.chain, "token_address": cfg["asset"]}
    )
    lend_path = "/x402/lend-vaults?" + urllib.parse.urlencode(
        {"chain": args.chain, "asset": cfg["asset_symbol"]}
    )

    _, _, catalog = request_json("GET", "/catalog")
    _, _, preflight = request_json("POST", "/strategy-preflight", {"product": "backtest", **BACKTEST_REQUEST})
    net_ready = any(
        n.get("network") == cfg["network"] and n.get("ready")
        for n in (catalog.get("networks") or [])
    )

    registry_addr = args.registry.strip() or cfg["registry"]
    registry_check = verify_official_proof_rpc(
        cfg["rpc"], registry_addr, OFFICIAL_BACKTEST_SAMPLE_SHA256
    )

    if not args.pay:
        quotes = []
        for method, path, body in (
            ("GET", token_sec_path, None),
            ("GET", lend_path, None),
            ("POST", "/x402/backtest", BACKTEST_REQUEST),
        ):
            st, hdrs, _ = request_json(method, path, body)
            if st == 402:
                opt = select_evm_option(_decode_challenge(hdrs), cfg["network"], cfg["asset"])
                quotes.append(
                    {
                        "route": path.split("?", 1)[0],
                        "price_usd": int(opt["amount"]) / 1_000_000,
                        "asset": cfg["asset_symbol"],
                        "payTo": opt["payTo"],
                    }
                )
            else:
                quotes.append({"route": path.split("?", 1)[0], "http_status": st})
        print(
            json.dumps(
                {
                    "mode": "dry-run",
                    "spent_usd": 0.0,
                    "chain": cfg["name"],
                    "network": cfg["network"],
                    "erc8004_id": cfg["erc8004_id"],
                    "network_ready": net_ready,
                    "preflight_usd": preflight.get("usd") if isinstance(preflight, dict) else None,
                    "registry_official_proof_check": registry_check,
                    "quotes": quotes,
                },
                indent=2,
            )
        )
        return

    private_key = (os.environ.get("EVM_PRIVATE_KEY") or "").strip()
    if not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY to run with --pay.")

    spent = 0.0
    st_sec, sec_body, cost = _pay_x402(
        private_key, cfg, "GET", token_sec_path, remaining_budget_usd=args.max_usd - spent
    )
    spent += cost

    st_lend, lend_body, cost = _pay_x402(
        private_key, cfg, "GET", lend_path, remaining_budget_usd=args.max_usd - spent
    )
    spent += cost

    st_bt, bt_body, cost = _pay_x402(
        private_key,
        cfg,
        "POST",
        "/x402/backtest",
        BACKTEST_REQUEST,
        remaining_budget_usd=args.max_usd - spent,
    )
    spent += cost

    order_id = bt_body.get("order_id")
    order_token = bt_body.get("order_token")
    final_state = bt_body.get("state")
    anchor_info = None
    report_hex = None

    if order_id and order_token:
        hdrs = {"X-Order-Token": order_token}
        deadline = time.time() + 150
        while final_state not in ("DELIVERED", "FAILED_CONFIRMED", "CANCELLED") and time.time() < deadline:
            time.sleep(5)
            _, _, sbody = request_json("GET", f"/orders/{order_id}", None, hdrs)
            if isinstance(sbody, dict):
                final_state = sbody.get("state")
        if final_state == "DELIVERED":
            _, _, rec = request_json("GET", f"/orders/{order_id}/receipt", None, hdrs)
            _, _, res = request_json("GET", f"/orders/{order_id}/result", None, hdrs)
            rep_bytes, report_hex = _digest_bytes32(
                rec if isinstance(rec, dict) else {},
                res if isinstance(res, dict) else {},
            )
            if args.anchor_receipt:
                anchor_info = _anchor_onchain(
                    cfg["rpc"],
                    cfg["chain_id"],
                    registry_addr,
                    private_key,
                    str(order_id),
                    rep_bytes,
                )

    print(
        json.dumps(
            {
                "mode": "pay",
                "chain": cfg["name"],
                "network": cfg["network"],
                "spent_usd": round(spent, 6),
                "token_security": {
                    "http": st_sec,
                    "tx": sec_body.get("settlement_tx"),
                    "warning_level": (sec_body.get("token_security") or {}).get("warning_level"),
                },
                "lend_vaults": {
                    "http": st_lend,
                    "tx": lend_body.get("settlement_tx"),
                    "vault_count": len((lend_body.get("lend_vaults") or {}).get("vaults") or []),
                },
                "backtest": {
                    "http": st_bt,
                    "order_id": order_id,
                    "final_state": final_state,
                    "tx": bt_body.get("settlement_tx"),
                    "report_sha256": report_hex,
                },
                "registry_official_proof_check": registry_check,
                "anchor_receipt": anchor_info,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
