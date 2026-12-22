"""Buy a prepaid credit pack via 1-step x402 v2, then pay Agent API calls from the balance.

Packs: $5 -> $5.50, $25 -> $30.00, $100 -> $130.00 of credit. Credit is valid for 365 days.
After the purchase every paid call needs only the header `X-Credit-Token`: no signature and
no chain transaction per call.

The token is created on your side and saved to a local file before the payment. A retry after
a network error then names the same balance, so you cannot lose a paid pack.

Requirements:
    pip install eth-account

Usage:
    export EVM_PRIVATE_KEY=0x...            # Wallet holding the pack price in a supported stablecoin
    export ANALYZER_PACK_USD=5              # 5, 25 or 100 (default 5)
    export X402_NETWORK=eip155:8453         # Optional, same values as examples/signal_x402.py
    export X402_ASSET=0x...                 # Optional token address when a chain offers several assets
    export ANALYZER_CREDIT_TOKEN_FILE=...   # Optional, default ./analyzer_credit_token.txt
    python examples/credit_pack_x402.py
"""
import base64
import json
import os
import secrets

from signal_x402 import DEFAULT_NETWORK, request_json, select_evm_option, sign_evm_payment


def load_or_create_token(path: str) -> str:
    """Return the saved token, or create one and save it with owner-only access before any payment."""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            token = handle.read().strip()
        if token:
            return token
    token = "act_" + secrets.token_urlsafe(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(token + "\n")
    return token


def main():
    private_key = (os.environ.get("EVM_PRIVATE_KEY") or os.environ.get("BASE_PRIVATE_KEY") or "").strip()
    if not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) with the pack price in a supported stablecoin.")
    pack_usd = int(os.environ.get("ANALYZER_PACK_USD", "5"))
    if pack_usd not in (5, 25, 100):
        raise SystemExit("ANALYZER_PACK_USD must be 5, 25 or 100.")
    target_network = os.environ.get("X402_NETWORK", DEFAULT_NETWORK).strip() or DEFAULT_NETWORK
    target_asset = os.environ.get("X402_ASSET", "").strip()
    token_file = os.environ.get("ANALYZER_CREDIT_TOKEN_FILE", "analyzer_credit_token.txt")

    token = load_or_create_token(token_file)
    credit_header = {"X-Credit-Token": token}
    path = f"/x402/credits?pack_usd={pack_usd}"

    status, headers, body = request_json("GET", path, headers=credit_header)
    if status != 402:
        raise SystemExit(f"Expected 402 challenge, got {status}: {body}")
    header_b64 = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    challenge = json.loads(base64.b64decode(header_b64))
    accepted = select_evm_option(challenge, target_network, target_asset)

    x402_payload = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": sign_evm_payment(private_key, accepted),
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    encoded_sig = base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()

    status2, _, result = request_json("GET", path, headers={**credit_header, "PAYMENT-SIGNATURE": encoded_sig})
    print("Purchase HTTP:", status2)
    if isinstance(result, dict):
        result.pop("credit_token", None)   # The token stays in the local file only.
        result.pop("order_token", None)
    print(json.dumps(result, indent=2))
    if status2 == 202:
        print("Settlement is not final yet. Run the script again in 15 seconds to read the balance; do not pay twice.")

    status3, _, balance = request_json("GET", "/credits/balance", headers=credit_header)
    print("Balance HTTP:", status3)
    print(json.dumps(balance, indent=2))
    print(f"Token file: {token_file}  (send its content as the X-Credit-Token header, or set ANALYZER_CREDIT_TOKEN)")


if __name__ == "__main__":
    main()
