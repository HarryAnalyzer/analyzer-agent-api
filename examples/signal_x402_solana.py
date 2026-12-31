"""Buy one closed-candle technical pattern signal via 1-step x402 v2 on Solana ($0.02 SPL USDC, gas sponsored).

Requirements:
    pip install solders

Usage:
    export SOLANA_PRIVATE_KEY=<base58-64-byte-keypair>  # Wallet holding >= 0.02 USDC on Solana mainnet (no SOL required)
    python examples/signal_x402_solana.py

The script prints the result and the Solana transaction that settled the payment, with a link to an explorer.
The Python client does the same in one call:
    AnalyzerAgentClient(network="solana").buy_signal(timeframe="15m", symbol="BTC/USDT")
"""
import base64
import json
import os
import urllib.request

from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import MessageV0, to_bytes_versioned
from solders.pubkey import Pubkey
from solders.signature import Signature
from solders.transaction import VersionedTransaction

from signal_x402 import request_json

SOLANA_NETWORK = "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp"
SOLANA_RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
SPL_TOKEN_PROGRAM = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
ASSOCIATED_TOKEN_PROGRAM = Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL")
COMPUTE_BUDGET_PROGRAM = Pubkey.from_string("ComputeBudget111111111111111111111111111111")


def derive_ata(owner: Pubkey, mint: Pubkey) -> Pubkey:
    ata, _ = Pubkey.find_program_address(
        [bytes(owner), bytes(SPL_TOKEN_PROGRAM), bytes(mint)],
        ASSOCIATED_TOKEN_PROGRAM,
    )
    return ata


def fetch_recent_blockhash() -> Hash:
    req = urllib.request.Request(
        SOLANA_RPC,
        data=json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getLatestBlockhash",
            "params": [{"commitment": "finalized"}],
        }).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    return Hash.from_string(data["result"]["value"]["blockhash"])


def build_partial_svm_tx(keypair: Keypair, accepted: dict) -> str:
    fee_payer = Pubkey.from_string(accepted["extra"]["feePayer"])
    mint = Pubkey.from_string(accepted["asset"])
    recipient = Pubkey.from_string(accepted["payTo"])
    amount = int(accepted["amount"])
    source_ata = derive_ata(keypair.pubkey(), mint)
    dest_ata = derive_ata(recipient, mint)

    # Standard @x402/svm compute budget envelope (facilitators reject oversized CU limits like 200_000)
    cu_limit = Instruction(
        COMPUTE_BUDGET_PROGRAM,
        bytes([2]) + (20_000).to_bytes(4, "little"),
        [],
    )
    cu_price = Instruction(
        COMPUTE_BUDGET_PROGRAM,
        bytes([3]) + (1).to_bytes(8, "little"),
        [],
    )
    transfer_checked = Instruction(
        SPL_TOKEN_PROGRAM,
        bytes([12]) + amount.to_bytes(8, "little") + bytes([6]),
        [
            AccountMeta(source_ata, is_signer=False, is_writable=True),
            AccountMeta(mint, is_signer=False, is_writable=False),
            AccountMeta(dest_ata, is_signer=False, is_writable=True),
            AccountMeta(keypair.pubkey(), is_signer=True, is_writable=False),
        ],
    )
    message = MessageV0.try_compile(
        payer=fee_payer,
        instructions=[cu_limit, cu_price, transfer_checked],
        address_lookup_table_accounts=[],
        recent_blockhash=fetch_recent_blockhash(),
    )
    msg_bytes = to_bytes_versioned(message)
    buyer_sig = keypair.sign_message(msg_bytes)
    tx = VersionedTransaction.populate(message, [Signature.default(), buyer_sig])
    return base64.b64encode(bytes(tx)).decode()


def main():
    raw_key = os.environ.get("SOLANA_PRIVATE_KEY", "").strip()
    if not raw_key:
        raise SystemExit("Set SOLANA_PRIVATE_KEY (Base58 keypair holding >= $0.02 USDC on Solana).")
    keypair = Keypair.from_base58_string(raw_key)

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
    accepted = next(
        (opt for opt in challenge.get("accepts", []) if opt.get("network") == SOLANA_NETWORK),
        None,
    )
    if accepted is None:
        raise SystemExit(f"Solana ({SOLANA_NETWORK}) is not active in challenge accepts.")

    x402_payload = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": {"transaction": build_partial_svm_tx(keypair, accepted)},
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    encoded_sig = base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()

    status2, headers2, result = request_json("POST", "/x402/signal", payload, {"PAYMENT-SIGNATURE": encoded_sig})
    print("HTTP:", status2)
    print(json.dumps(result, indent=2))

    # The settlement: the answer names the transaction, and the PAYMENT-RESPONSE header holds the same record.
    settlement = None
    receipt_b64 = next((value for name, value in (headers2 or {}).items() if name.lower() == "payment-response"), None)
    if receipt_b64:
        try:
            settlement = json.loads(base64.b64decode(receipt_b64))
        except ValueError:
            settlement = None
    tx = (result or {}).get("settlement_tx") if isinstance(result, dict) else None
    tx = tx or (settlement or {}).get("transaction")
    if tx:
        print("Solana settlement transaction:", tx)
        print("Explorer: https://solscan.io/tx/" + str(tx))
    else:
        print("No settlement transaction in the answer (HTTP %s)." % status2)


if __name__ == "__main__":
    main()
