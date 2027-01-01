"""Multi-chain x402 v2 starter covering all 8 EVM chains / 12 plain EVM stablecoin rails.

For Circle Gateway nanopayments on Arc (the 13th EVM option, extra.name == "GatewayWalletBatched"), run:
    python examples/arc_x402.py --gateway

For Solana SPL USDC (solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp), run:
    python examples/signal_x402_solana.py

Presets:
    base         -> eip155:8453  USDC (EIP-3009, gasless)
    arbitrum     -> eip155:42161 USDC (EIP-3009, gasless)
    avalanche    -> eip155:43114 USDC (EIP-3009, gasless)
    polygon      -> eip155:137   Native USDC (EIP-3009, gasless)
    bsc-usd1     -> eip155:56    USD1 (EIP-3009, gasless)
    bsc-usdt     -> eip155:56    USDT (Permit2, one-time approve)
    bsc-usdc     -> eip155:56    USDC (Permit2, one-time approve)
    robinhood    -> eip155:4663  USDG (EIP-3009, gasless)
    arc          -> eip155:5042  USDC (EIP-3009, gasless; plain transfer, not GatewayWalletBatched)
    xlayer-usdg  -> eip155:196   USDG (EIP-3009, gasless)
    xlayer-usdt0 -> eip155:196   USDT0 (EIP-3009, gasless)
    xlayer-usdc  -> eip155:196   USDC (EIP-3009, gasless)

Install:
    pip install eth-account

Usage:
    # Free dry-run (inspects live 402 challenge & selected rail; spends $0.00)
    python examples/multichain_x402.py --chain robinhood --dry-run

    # Live $0.02 closed-candle signal purchase
    EVM_PRIVATE_KEY=0x... python examples/multichain_x402.py --chain arbitrum --pay
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
from pathlib import Path

# Allow running from either repository root or examples/
_EXAMPLES_DIR = str(Path(__file__).resolve().parent)
if _EXAMPLES_DIR not in sys.path:
    sys.path.insert(0, _EXAMPLES_DIR)

from signal_x402 import request_json, select_evm_option, sign_evm_payment  # noqa: E402

CHAIN_PRESETS: dict[str, dict[str, str]] = {
    "base": {
        "network": "eip155:8453",
        "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        "label": "Base USDC (EIP-3009, gasless)",
    },
    "arbitrum": {
        "network": "eip155:42161",
        "asset": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
        "label": "Arbitrum One USDC (EIP-3009, gasless)",
    },
    "avalanche": {
        "network": "eip155:43114",
        "asset": "0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E",
        "label": "Avalanche C-Chain USDC (EIP-3009, gasless)",
    },
    "polygon": {
        "network": "eip155:137",
        "asset": "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359",
        "label": "Polygon Native USDC (EIP-3009, gasless)",
    },
    "bsc-usd1": {
        "network": "eip155:56",
        "asset": "0x8d0D000Ee44948FC98c9B98A4FA4921476f08B0d",
        "label": "BNB Smart Chain USD1 (EIP-3009, gasless)",
    },
    "bsc-usdt": {
        "network": "eip155:56",
        "asset": "0x55d398326f99059fF775485246999027B3197955",
        "label": "BNB Smart Chain USDT (Permit2, one-time approve)",
    },
    "bsc-usdc": {
        "network": "eip155:56",
        "asset": "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d",
        "label": "BNB Smart Chain USDC (Permit2, one-time approve)",
    },
    "robinhood": {
        "network": "eip155:4663",
        "asset": "0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168",
        "label": "Robinhood Chain USDG (EIP-3009, gasless)",
    },
    "arc": {
        "network": "eip155:5042",
        "asset": "0x3600000000000000000000000000000000000000",
        "label": "Arc USDC (EIP-3009, gasless)",
    },
    "xlayer-usdg": {
        "network": "eip155:196",
        "asset": "0x4ae46a509F6b1D9056937BA4500cb143933D2dc8",
        "label": "X Layer USDG (EIP-3009, gasless)",
    },
    "xlayer-usdt0": {
        "network": "eip155:196",
        "asset": "0x779Ded0c9e1022225f8E0630b35a9b54bE713736",
        "label": "X Layer USDT0 (EIP-3009, gasless)",
    },
    "xlayer-usdc": {
        "network": "eip155:196",
        "asset": "0xB6CEceAB302E2E4948951eE7843FC24E92933061",
        "label": "X Layer USDC (EIP-3009, gasless)",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-chain x402 v2 starter for Analyzer Finance Agent API")
    parser.add_argument("--chain", required=True, choices=sorted(CHAIN_PRESETS.keys()))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", default=True, help="Inspect 402 challenge without paying (default).")
    group.add_argument("--pay", action="store_true", help="Sign and submit live $0.02 x402 payment.")
    args = parser.parse_args()

    preset = CHAIN_PRESETS[args.chain]
    _, _, catalog = request_json("GET", "/catalog")
    inventory = catalog.get("inventory") or []
    if not catalog.get("products", {}).get("signal") or not inventory:
        raise SystemExit("Signal product currently unavailable.")

    item = inventory[0]
    payload = {
        "product": "signal",
        "market": item["market"],
        "symbol": item["symbol"],
        "timeframe": item["timeframe"],
        "pattern_id": item["pattern_id"],
    }

    status, headers, body = request_json("POST", "/x402/signal", payload)
    if status != 402:
        raise SystemExit(f"Expected 402 challenge, got HTTP {status}: {body}")

    header_b64 = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    challenge = json.loads(base64.b64decode(header_b64))
    accepted = select_evm_option(challenge, preset["network"], preset["asset"])

    if not args.pay:
        print(
            json.dumps(
                {
                    "mode": "dry-run",
                    "spent_usd": 0.0,
                    "preset": args.chain,
                    "label": preset["label"],
                    "sample_signal_request": payload,
                    "selected_accept": accepted,
                },
                indent=2,
            )
        )
        return

    private_key = (os.environ.get("EVM_PRIVATE_KEY") or os.environ.get("BASE_PRIVATE_KEY") or "").strip()
    if not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) to run with --pay.")

    x402_payload = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": sign_evm_payment(private_key, accepted),
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    encoded_sig = base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()

    status2, _, result = request_json("POST", "/x402/signal", payload, {"PAYMENT-SIGNATURE": encoded_sig})
    print(f"HTTP: {status2} ({preset['label']})")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
