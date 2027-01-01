# `analyzer-agent-api`

<!-- mcp-name: io.github.HarryAnalyzer/analyzer-agent-api -->

Zero-dependency **Python client** and **MCP stdio bridge** for the [Analyzer Finance Agent API](https://analyzer.finance/agents/).

- **Market Technical & Verdict Snapshot** — `$0.05 / call` (instant `200 OK`, 100% PostgreSQL TA/MTF/regime/verdict snapshot, never `409` on quiet candles)
- **Cross-Venue Derivatives & Funding Arb** — `$0.05 / call` (instant `200 OK`, 7 venues: Binance USDT-M, Bybit, OKX, Bitget, Hyperliquid, dYdX & Lighter — single-symbol or `top_arb` scanner)
- **Closed-Candle Technical Signals** — `$0.02 / call` (instant `200 OK`, 5 lookup modes + boolean `AND`/`OR`/`()`/`NOT` expressions, `5m..1w`; `matched: false` when no requested pattern fired)
- **Historical Strategy Backtests** — `$0.02 / day` (`$0.60`/30d, `$7.30`/1y; 4-field shorthand or full inline `strategy_plan`, 1 day to 2 years)
- **Shared TP/SL Grid Optimization** — `$0.20 / day` (`$6.00`/30d, `$73.00`/1y; 2 to 250 combinations, no per-trial fee)
- **9 Mainnet Chains (14 Payment Options):** Base (`USDC`), Solana (`SPL USDC`), BNB Smart Chain (`USDT`, `USDC`, `USD1`), Arbitrum One (`USDC`), Polygon (`Native USDC`), Avalanche C-Chain (`USDC`), Robinhood Chain (`USDG`), Circle's Arc (`USDC` plain EIP-3009 or Circle Gateway `GatewayWalletBatched`), and X Layer (`USDG`, `USDT0`, `USDC`). On calls with input, `PAYMENT-REQUIRED` carries the same 14 `accepts[]` options as the JSON body while `extensions.bazaar` stays in the JSON body; the client selects plain EIP-3009/Permit2 options (skipping `GatewayWalletBatched` on Arc).

No account, no API key, and no manual approval required.

## Installation

```bash
# Core discovery, MCP, A2A, and stdio MCP bridge (zero dependencies)
pip install analyzer-agent-api

# Include automatic 1-step x402 v2 EVM signing (EIP-3009 & Permit2)
pip install "analyzer-agent-api[evm]"

# Include automatic 1-step x402 v2 Solana signing (SPL USDC, the facilitator pays the network fee)
pip install "analyzer-agent-api[solana]"
```

## Quick Start

```python
from analyzer_agent_api import AnalyzerAgentClient

client = AnalyzerAgentClient()

# Free live closed-candle inventory & pricing
catalog = client.catalog()
print("Signal preview rows:", len(catalog["inventory"]), "Prices:", catalog["prices"])

# Paid 1-step x402 purchases ($0.02 to $0.05 USDC on Base, or set network="eip155:42161" / "eip155:4663" / "eip155:5042" / "eip155:196" / etc.)
paid_client = AnalyzerAgentClient(evm_private_key="0x...", network="eip155:8453")
snap = paid_client.buy_snapshot(symbol="BTC/USDT", timeframe="1h")
print(snap["snapshot"]["verdict"])

arb = paid_client.buy_derivatives(symbol="BTC/USDT")
print(arb["derivatives"]["arbitrage"])

order = paid_client.buy_signal(timeframe="15m", symbol="BTC/USDT")
print(order["signal"])
```

## Pay on Solana

Give the client the Base58 text of a Solana keypair (or set `SOLANA_PRIVATE_KEY`) and choose the Solana network. The wallet needs SPL USDC only, no SOL. The client reads one recent blockhash from `SOLANA_RPC_URL` (default: the public mainnet RPC). This is in the source of this repository; it is on PyPI from the first release after `1.6.0`.

```python
from analyzer_agent_api import AnalyzerAgentClient

client = AnalyzerAgentClient(solana_private_key="<base58 keypair>", network="solana")
snap = client.buy_snapshot(symbol="SOL/USDT", timeframe="1h")
print(client.last_payment)            # network and transaction of the settlement

# Any instant product by the last part of its route (GET /products lists them):
vaults = client.buy_product("lend-vaults", {"chain": "solana", "asset": "USDC"})
risk = client.buy_product("address-risk", {"chain": "solana", "address": "<Solana address>"})
```

## Prepaid Credit (No Wallet per Call)

Buy a pack once (`$5`, `$25` or `$100`, with a 10%, 20% or 30% bonus) with one x402 payment at `/api/v1/agent-sales/x402/credits`. Then give the client the returned `credit_token`. Every paid call is charged to the balance. Needs version `1.3.0` or later.

```python
client = AnalyzerAgentClient(credit_token="act_...")   # or set ANALYZER_CREDIT_TOKEN
snap = client.buy_snapshot(symbol="BTC/USDT", timeframe="1h")
print(client.credit_balance()["balance_usd"])
```

The stdio MCP bridge reads `ANALYZER_CREDIT_TOKEN` too, so MCP hosts that cannot sign a payment can use every paid tool.

## CLI & MCP Stdio Bridge

```bash
# Inspect live catalog, free samples, or 56 MCP tools
analyzer-agent-api catalog
analyzer-agent-api samples
analyzer-agent-api tools

# Run as a stdio MCP bridge (e.g. with uvx or pipx)
analyzer-agent-api mcp-stdio
```

## Links

- **Docs & Interactive Workbench:** https://analyzer.finance/agents/
- **OpenAPI 3.1 (`x-payment-info`):** https://analyzer.finance/api/v1/agent-sales/openapi.json
- **A2A Agent Card:** https://analyzer.finance/.well-known/agent-card.json
- **GitHub Repository:** https://github.com/HarryAnalyzer/analyzer-agent-api

## License

MIT
