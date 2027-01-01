"""Buy one closed-candle technical pattern signal via 1-step x402 v2 ($0.02 on any supported EVM chain).

Supports both EIP-3009 (Base, Arbitrum, Polygon, Avalanche, Arc USDC, BSC USD1, Robinhood Chain USDG, and X Layer
USDG/USDT0/USDC) and canonical Permit2 (BSC USDT/USDC after one-time ERC-20 approval to Permit2). For Circle Gateway
nanopayments on Arc (`GatewayWalletBatched`), use `examples/arc_x402.py --gateway`.

Requirements:
    pip install eth-account

Usage:
    export EVM_PRIVATE_KEY=0x...         # Wallet holding >= $0.02 stablecoin (or BASE_PRIVATE_KEY)
    export X402_NETWORK=eip155:8453      # Optional: eip155:8453, eip155:56, eip155:42161, eip155:137, eip155:43114, eip155:4663, eip155:5042, eip155:196
    export X402_ASSET=0x...              # Optional token address when a chain offers multiple assets (e.g. BSC or X Layer)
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
DEFAULT_NETWORK = "eip155:8453"
PERMIT2_ADDRESS = "0x000000000022D473030F116dDEE9F6B43aC78BA3"
X402_EXACT_PERMIT2_PROXY = "0x402085c248EeA27D92E8b30b2C58ed07f9E20001"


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


def sign_permit2(private_key: str, accepted: dict) -> dict:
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
            "permitted": {"token": accepted["asset"], "amount": int(accepted["amount"])},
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


def sign_evm_payment(private_key: str, accepted: dict) -> dict:
    if (accepted.get("extra") or {}).get("assetTransferMethod") == "permit2":
        return sign_permit2(private_key, accepted)
    return sign_eip3009(private_key, accepted)


def _is_gateway_option(option: dict) -> bool:
    extra = option.get("extra") or {}
    return extra.get("name") == "GatewayWalletBatched" or extra.get("verifyingContract") is not None


def select_evm_option(challenge: dict, preferred_network: str, preferred_asset: str = "") -> dict:
    # Filter out Circle Gateway nanopayments (extra.name == "GatewayWalletBatched"), which share
    # network/asset/amount with plain Arc USDC but require Gateway signing (see examples/arc_x402.py).
    accepts = [opt for opt in (challenge.get("accepts") or []) if not _is_gateway_option(opt)]
    asset_lc = preferred_asset.strip().lower()
    if asset_lc:
        for option in accepts:
            if option.get("network") == preferred_network and str(option.get("asset", "")).lower() == asset_lc:
                return option
    for option in accepts:
        if option.get("network") == preferred_network:
            return option
    for option in accepts:
        if str(option.get("network", "")).startswith("eip155:"):
            return option
    raise SystemExit(f"No matching EVM network found in challenge accepts: {accepts}")


def main():
    private_key = (os.environ.get("EVM_PRIVATE_KEY") or os.environ.get("BASE_PRIVATE_KEY") or "").strip()
    if not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) with >= $0.02 stablecoin.")
    target_network = os.environ.get("X402_NETWORK", DEFAULT_NETWORK).strip() or DEFAULT_NETWORK
    target_asset = os.environ.get("X402_ASSET", "").strip()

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
    }

    status, headers, body = request_json("POST", "/x402/signal", payload)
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

    status2, _, result = request_json("POST", "/x402/signal", payload, {"PAYMENT-SIGNATURE": encoded_sig})
    print("HTTP:", status2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
