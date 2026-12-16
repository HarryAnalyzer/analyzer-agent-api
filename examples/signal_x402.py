"""Buy one closed-candle technical pattern signal via 1-step x402 v2 ($0.02 Base USDC).

Requirements:
    pip install eth-account

Usage:
    export BASE_PRIVATE_KEY=0x...   # Wallet holding >= 0.02 USDC on Base mainnet (chainId 8453)
    python examples/signal_x402.py
"""
import base64
import json
import os
import secrets
import time
import urllib.error
import urllib.request

from eth_account import Account
from eth_account.messages import encode_typed_data

BASE_URL = "https://analyzer.finance/api/v1/agent-sales"
BASE_USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"


def request_json(method: str, path: str, body: dict | None = None, headers: dict | None = None):
    hdrs = {"Content-Type": "application/json", **(headers or {})}
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE_URL + path, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, dict(resp.headers), json.loads(resp.read().decode())
    except urllib.error.HTTPError as err:
        raw = err.read().decode()
        try:
            parsed = json.loads(raw)
        except ValueError:
            parsed = raw
        return err.code, dict(err.headers), parsed


def sign_eip3009(private_key: str, accepted: dict) -> dict:
    payer = Account.from_key(private_key).address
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
            "name": "USD Coin",
            "version": "2",
            "chainId": 8453,
            "verifyingContract": BASE_USDC,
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


def main():
    private_key = os.environ.get("BASE_PRIVATE_KEY", "").strip()
    if not private_key:
        raise SystemExit("Set BASE_PRIVATE_KEY (Base mainnet wallet with >= $0.02 USDC).")

    _, _, catalog = request_json("GET", "/catalog")
    if not catalog.get("products", {}).get("signal") or not catalog.get("inventory"):
        raise SystemExit("Signal product currently unavailable.")

    item = catalog["inventory"][0]
    payload = {
        "product": "signal",
        "market": item["market"],
        "symbol": item["symbol"],
        "timeframe": item["timeframe"],
        "pattern_id": item["pattern_id"],
        "max_age_seconds": 3600,
    }

    status, headers, body = request_json("POST", "/x402/signal", payload)
    if status != 402:
        raise SystemExit(f"Expected 402 challenge, got {status}: {body}")

    header_b64 = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    challenge = json.loads(base64.b64decode(header_b64))
    accepted = challenge["accepts"][0]

    x402_payload = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": sign_eip3009(private_key, accepted),
    }
    encoded_sig = base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()

    status2, _, result = request_json("POST", "/x402/signal", payload, {"PAYMENT-SIGNATURE": encoded_sig})
    print("HTTP:", status2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
