"""Pay the Analyzer Finance Agent API on Arc (eip155:5042), Circle's network.

Each 402 answer has two Arc options at the same price. `extra.name` tells them apart:

    USDC                   Plain x402. One EIP-3009 USDC transfer on Arc. The buyer pays no gas.
    GatewayWalletBatched   Circle Gateway nanopayment. The price comes out of the USDC balance that
                           the wallet holds in Circle Gateway, with no transaction for each call.

The product is a market snapshot ($0.05).

Install:
    pip install eth-account

Usage:
    # Dry run: shows the selected option. Spends nothing and needs no key.
    python examples/arc_x402.py
    python examples/arc_x402.py --gateway

    # Plain x402: the wallet needs USDC on Arc
    EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --pay

    # Gateway nanopayment: move USDC into Circle Gateway once, then pay from that balance
    EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --deposit 0.5
    EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --gateway --pay

--deposit sends two transactions on Arc (approve, deposit). Gas is paid in USDC and is a small part of a cent.
More about Gateway balances: https://developers.circle.com/gateway-nanopayments/quickstarts/buyer
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import secrets
import sys
import time
import urllib.parse
import urllib.request
from decimal import Decimal
from pathlib import Path

# Allow running from either repository root or examples/
_EXAMPLES_DIR = str(Path(__file__).resolve().parent)
if _EXAMPLES_DIR not in sys.path:
    sys.path.insert(0, _EXAMPLES_DIR)

from signal_x402 import request_json, sign_eip3009  # noqa: E402

ARC = "eip155:5042"
GATEWAY_NAME = "GatewayWalletBatched"
ARC_RPC = os.environ.get("ARC_RPC", "https://rpc.mainnet.arc.io")
ARC_USDC = "0x3600000000000000000000000000000000000000"
GATEWAY_WALLET = "0x77777777Dcc4d5A8B6E418Fd04D8997ef11000eE"
GATEWAY_BALANCES = "https://gateway-api.circle.com/v1/balances"
ARC_GATEWAY_DOMAIN = 26


def arc_options(challenge: dict) -> dict[str, dict]:
    """Return the Arc options of a 402 challenge as {"plain": ..., "gateway": ...}."""
    options: dict[str, dict] = {}
    for option in challenge.get("accepts") or []:
        if option.get("network") == ARC:
            is_gateway = (option.get("extra") or {}).get("name") == GATEWAY_NAME
            options.setdefault("gateway" if is_gateway else "plain", option)
    return options


def sign_gateway(private_key: str, accepted: dict) -> dict:
    """Sign a Circle Gateway nanopayment.

    The message is the same EIP-3009 TransferWithAuthorization. Two things differ from a plain payment:
    the EIP-712 contract is the Gateway Wallet, and Circle needs a validity of at least 7 days.
    """
    from eth_account import Account
    from eth_account.messages import encode_typed_data

    extra = accepted["extra"]
    now = int(time.time())
    auth = {
        "from": Account.from_key(private_key).address,
        "to": accepted["payTo"],
        "value": str(accepted["amount"]),
        "validAfter": str(now - 600),
        "validBefore": str(now + int(accepted["maxTimeoutSeconds"])),
        "nonce": "0x" + secrets.token_hex(32),
    }
    typed = encode_typed_data(
        domain_data={
            "name": extra["name"],
            "version": extra["version"],
            "chainId": int(ARC.split(":", 1)[1]),
            "verifyingContract": extra["verifyingContract"],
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
            **auth,
            "value": int(auth["value"]),
            "validAfter": int(auth["validAfter"]),
            "validBefore": int(auth["validBefore"]),
        },
    )
    signature = Account.sign_message(typed, private_key).signature.hex()
    return {"authorization": auth, "signature": signature if signature.startswith("0x") else "0x" + signature}


def post_json(url: str, body: dict) -> dict:
    headers = {"Content-Type": "application/json", "User-Agent": "analyzer-agent-api-example"}
    request = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())


def arc_rpc(method: str, params: list):
    answer = post_json(ARC_RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if answer.get("error"):
        raise SystemExit(f"Arc RPC {method}: {answer['error'].get('message')}")
    return answer.get("result")


def gateway_balance(address: str) -> Decimal:
    body = {"token": "USDC", "sources": [{"depositor": address, "domain": ARC_GATEWAY_DOMAIN}]}
    return sum((Decimal(row["balance"]) for row in post_json(GATEWAY_BALANCES, body)["balances"]), Decimal(0))


def deposit_to_gateway(private_key: str, usdc: Decimal) -> None:
    """Approve and deposit USDC into the Circle Gateway Wallet on Arc, then show the new balance."""
    from eth_account import Account

    address = Account.from_key(private_key).address
    units = int(usdc * 10**6)
    if units <= 0:
        raise SystemExit("--deposit needs an amount above 0.")
    word = lambda value: format(value, "064x")  # noqa: E731
    calls = [
        ("approve", ARC_USDC, "0x095ea7b3" + word(int(GATEWAY_WALLET, 16)) + word(units)),
        ("deposit", GATEWAY_WALLET, "0x47e7ef24" + word(int(ARC_USDC, 16)) + word(units)),
    ]
    for name, contract, data in calls:
        gas = int(arc_rpc("eth_estimateGas", [{"from": address, "to": contract, "data": data}]), 16)
        signed = Account.sign_transaction(
            {
                "chainId": int(ARC.split(":", 1)[1]),
                "nonce": int(arc_rpc("eth_getTransactionCount", [address, "pending"]), 16),
                "to": contract,
                "value": 0,
                "data": data,
                "gas": gas * 13 // 10,
                "gasPrice": int(arc_rpc("eth_gasPrice", []), 16) * 12 // 10,
            },
            private_key,
        )
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        tx_hash = arc_rpc("eth_sendRawTransaction", ["0x" + bytes(raw).hex()])
        print(f"{name}: https://explorer.arc.io/tx/{tx_hash}")
        for _ in range(60):
            receipt = arc_rpc("eth_getTransactionReceipt", [tx_hash])
            if receipt:
                break
            time.sleep(1)
        else:
            raise SystemExit(f"The {name} transaction is not confirmed yet. Look at the link before you try again.")
        if int(receipt["status"], 16) != 1:
            raise SystemExit(f"The {name} transaction failed.")
    print(f"Deposited {usdc} USDC. Gateway balance on Arc now: {gateway_balance(address)} USDC")
    print("If the balance does not show the deposit yet, wait a minute before you pay.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pay the Analyzer Finance Agent API on Arc")
    parser.add_argument("--gateway", action="store_true", help="Use the Circle Gateway nanopayment option.")
    parser.add_argument("--pay", action="store_true", help="Sign and send the $0.05 payment. Without it, nothing is spent.")
    parser.add_argument("--deposit", type=Decimal, metavar="USDC", help="Move this much USDC into Circle Gateway, then stop.")
    parser.add_argument("--symbol", default="BTC/USDT")
    parser.add_argument("--timeframe", default="1h")
    args = parser.parse_args()
    private_key = os.environ.get("EVM_PRIVATE_KEY", "").strip()
    if (args.pay or args.deposit is not None) and not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY to run with --pay or --deposit.")
    if args.deposit is not None:
        deposit_to_gateway(private_key, args.deposit)
        return

    path = "/x402/snapshot?" + urllib.parse.urlencode({"symbol": args.symbol, "timeframe": args.timeframe})
    status, headers, body = request_json("GET", path)
    if status != 402:
        raise SystemExit(f"Expected a 402 challenge, got HTTP {status}: {body}")
    header = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    challenge = json.loads(base64.b64decode(header))

    options = arc_options(challenge)
    accepted = options.get("gateway" if args.gateway else "plain")
    if not accepted:
        raise SystemExit(f"This Arc option is not on offer now. Arc options: {sorted(options) or 'none'}")

    if not args.pay:
        print(json.dumps({"mode": "dry-run", "arc_options": sorted(options), "selected_accept": accepted}, indent=2))
        return

    payment = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": (sign_gateway if args.gateway else sign_eip3009)(private_key, accepted),
    }
    if challenge.get("extensions"):
        payment["extensions"] = challenge["extensions"]
    signed = base64.b64encode(json.dumps(payment, separators=(",", ":")).encode()).decode()

    status, headers, result = request_json("GET", path, headers={"PAYMENT-SIGNATURE": signed})
    print("HTTP:", status)
    receipt = headers.get("PAYMENT-RESPONSE") or headers.get("payment-response")
    if receipt:
        print("Receipt:", json.dumps(json.loads(base64.b64decode(receipt)), indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
