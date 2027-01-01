# Analyzer Finance Agent API (`x402 v2`, `MCP` & `A2A`)

[![Networks: Base · Solana · BSC · Arbitrum · Polygon · Avalanche · Robinhood · Arc · X Layer](https://img.shields.io/badge/Networks-Base%20%7C%20Solana%20%7C%20BSC%20%7C%20Arbitrum%20%7C%20Polygon%20%7C%20Avalanche%20%7C%20Robinhood%20%7C%20Arc%20%7C%20X%20Layer-0052FF)](https://analyzer.finance/agents/)
[![Protocol: x402 v2](https://img.shields.io/badge/Protocol-x402%20v2-00C805)](https://analyzer.finance/agents/docs/)
[![MCP: Streamable HTTP](https://img.shields.io/badge/MCP-Streamable%20HTTP-00C805)](https://analyzer.finance/.well-known/mcp/server-card.json)
[![A2A: v1.0 & v0.3](https://img.shields.io/badge/A2A-v1.0%20%26%20v0.3-00C805)](https://analyzer.finance/.well-known/agent-card.json)
[![Auth: Permissionless](https://img.shields.io/badge/Onboarding-Zero%20Signup-00C805)](https://analyzer.finance/agents/)
[![mcptry](https://mcptry.com/badge/io.github.HarryAnalyzer/analyzer-agent-api)](https://mcptry.com/servers/io.github.HarryAnalyzer/analyzer-agent-api)
[![Analyzer Finance Agent API MCP connector](https://glama.ai/mcp/connectors/io.github.HarryAnalyzer/analyzer-agent-api/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.HarryAnalyzer/analyzer-agent-api)
[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/harryanalyzer/analyzer-agent-api)
[![npm](https://img.shields.io/npm/v/analyzer-agent-mcp?label=npm%20MCP)](https://www.npmjs.com/package/analyzer-agent-mcp)
[![PyPI](https://img.shields.io/pypi/v/analyzer-agent-api?label=PyPI%20Client)](https://pypi.org/project/analyzer-agent-api/)

Permissionless **multi-network stablecoin (`x402 v2` across Base, Solana, BNB Smart Chain, Arbitrum, Polygon, Avalanche, Robinhood Chain, Arc, and X Layer)**, **Streamable HTTP MCP**, and **A2A (`v1.0` & `v0.3`)** market intelligence API for autonomous AI agents:

- **Market Technical, Behavioral & Verdict Snapshot** — `$0.05` per call (instant `200 OK`, 100% PostgreSQL TA/MTF/regime/verdict snapshot, never `409` on quiet candles)
- **Cross-Venue Perp Funding, OI & Arbitrage Snapshot** — `$0.05` per call (instant `200 OK`, 7 venues: Binance USDT-M, Bybit, OKX, Bitget, Hyperliquid, dYdX & Lighter — single-symbol or `top_arb` scanner)
- **Pre-Trade Token Scam-Risk Check with DEX Liquidity** — `$0.02` per call (EVM, Arc & Solana; a warning level of `none`, `warning` or `severe` with honeypot, impersonator, liquidity and volume findings; read-only, and the buyer decides)
- **Polymarket & Kalshi Scanner** — `$0.05` per call (`top_arb` pricing gaps, `search`, and 24h `movers`)
- **Closed-Candle Technical Signals** — `$0.02` per call (instant `200 OK` in ~2 seconds; `matched: false` when no requested pattern fired)
- **Deterministic Historical Backtests** — `$0.02` per day (`$0.60`/30d, `$7.30`/365d; 4-field shorthand or full inline `strategy_plan`)
- **Shared TP/SL Parameter Grid Optimization** — `$0.20` per day (`$6.00`/30d, `$73.00`/365d; 2 to 250 combos, zero per-trial fee; defaults to 25-combo symmetric TP/SL grid)
- **Prepaid Credit Packs** — pay `$5`, `$25` or `$100` once, get `$5.50`, `$30` or `$130` of credit, then pay any call above with an `X-Credit-Token` header and no new on-chain payment
- **Checks Before a Payment** — wallet address risk and x402 seller check, `$0.01` per call each (findings only)
- **More One-Call Data** — funding for one coin, indicator values, market movers, prediction-market search and DeFi yields at `$0.01`; correlation matrix and market regime at `$0.02`; stablecoin pegs and network fees at `$0.005`
- **Lend in a Morpho or Kamino Vault** — a vault list and a position reading at `$0.01`, and the unsigned deposit and withdraw transactions at `$0.02`; your wallet signs, and the money goes from your wallet straight to the vault (Morpho: Ethereum, Base, Arbitrum, Polygon, OP Mainnet, Robinhood Chain, Arc; Kamino Earn: Solana with `chain=solana`, one unsigned transaction that Kamino builds and Analyzer checks)
- **Stocks, ETFs and Indexes** — a quote of 1 to 5 tickers at `$0.005`, indicator values at `$0.01` and a correlation matrix at `$0.02`, from Yahoo Finance candles
- **Polymarket Order to Sign** — the unsigned order for one outcome with the EIP-712 message and the request to send, `$0.02` per call; your wallet signs and your agent sends it
- **Perp Orders on Hyperliquid and on Pacifica (Solana)** — an order as a message for your own trading key (market, limit, stop, take-profit); `venue` is `hyperliquid` (default) or `pacifica` with a Solana wallet; free to build, the venue takes a builder fee from a fill when the answer shows one; Analyzer holds no key and sends no order
- **Alert Plan** — `$19` for 7 days or `$79` for 30 days: up to 50 rules on signals, prices, funding, stablecoins, tokens and hacks, with a signed webhook and an event feed
- **Swap and Bridge with Token Check** — a free quote through LI.FI for your own wallet, with the token warnings in the same answer; one fixed fee inside the swap (Relay is temporarily paused)
- **Free Tools** — the product list (`GET /products`) and a position size calculator (`POST /tools/position-size`)

One page for each product, with inputs, a request and an example answer: <https://analyzer.finance/agents/products/>

**No account, no API key, no manual spending mandate, and no custom x402 adapter required.** Standard `x402 v2` clients (`@x402/fetch`, `@x402/evm`, `@x402/svm`, `x402-axios`, `x402-python`, PayAI, Ultravioleta DAO, Coinbase Bazaar) work out of the box across all 9 mainnet chains with facilitator-sponsored gas. On Circle's Arc, buyers can also pay with a **Circle Gateway nanopayment** ([how](#pay-on-arc)).

---

## Live Links & Machine Discovery

| Resource | URL |
|---|---|
| Interactive Workbench & Free Samples | https://analyzer.finance/agents/ |
| Integration Guide | https://analyzer.finance/agents/docs/ |
| Request & Response Examples | https://analyzer.finance/agents/examples/ |
| Live Catalog & Signal Inventory | https://analyzer.finance/api/v1/agent-sales/catalog |
| Free Verified Samples | https://analyzer.finance/api/v1/agent-sales/samples |
| OpenAPI 3.1 Schema (`x-payment-info`) | https://analyzer.finance/api/v1/agent-sales/openapi.json |
| x402 Discovery Manifest | https://analyzer.finance/.well-known/x402 |
| Streamable HTTP MCP Endpoint | https://analyzer.finance/api/v1/agent-sales/mcp |
| A2A JSON-RPC Endpoint (`v1.0` & `v0.3`) | https://analyzer.finance/api/v1/agent-sales/a2a |
| LLM Text Index (`llms.txt`) | https://analyzer.finance/llms.txt |
| A2A Agent Card | https://analyzer.finance/.well-known/agent-card.json |
| MCP Server Card | https://analyzer.finance/.well-known/mcp/server-card.json |
| MCP Discovery Manifest | https://analyzer.finance/.well-known/mcp.json |

---

## Pricing & Supported Networks

All prices are denominated in USD stablecoins (`USDC`, `USDT`, `USDT0`, `USD1`, `USDG`, scheme `exact`) and all 14 payment options across 9 mainnet chains run without gas for the buyer on each call:

| Network | CAIP-2 ID | Token / Mint | Authorization Method | Buyer Gas |
|---|---|---|---|---|
| Base | `eip155:8453` | USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` (6d) | EIP-3009 `TransferWithAuthorization` (`USD Coin`, v2) | None (gasless) |
| Solana | `solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp` | USDC `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` (6d) | SPL `TransferChecked` (`feePayer` sponsored) | None (no SOL needed) |
| BNB Smart Chain | `eip155:56` | USDT `0x55d398326f99059fF775485246999027B3197955` (18d) | Permit2 (`x402ExactPermit2Proxy`) | One-time `approve(Permit2)` |
| BNB Smart Chain | `eip155:56` | USDC `0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d` (18d) | Permit2 (`x402ExactPermit2Proxy`) | One-time `approve(Permit2)` |
| BNB Smart Chain | `eip155:56` | USD1 `0x8d0D000Ee44948FC98c9B98A4FA4921476f08B0d` (18d) | EIP-3009 `TransferWithAuthorization` (`World Liberty Financial USD`, v1) | None (gasless) |
| Arbitrum One | `eip155:42161` | USDC `0xaf88d065e77c8cC2239327C5EDb3A432268e5831` (6d) | EIP-3009 `TransferWithAuthorization` (`USD Coin`, v2) | None (gasless) |
| Polygon | `eip155:137` | Native USDC `0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359` (6d) | EIP-3009 `TransferWithAuthorization` (`USD Coin`, v2) | None (gasless) |
| Avalanche C-Chain | `eip155:43114` | USDC `0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E` (6d) | EIP-3009 `TransferWithAuthorization` (`USD Coin`, v2) | None (gasless) |
| Robinhood Chain | `eip155:4663` | USDG `0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168` (6d) | EIP-3009 `TransferWithAuthorization` (`Global Dollar`, v1) | None (gasless) |
| Arc | `eip155:5042` | USDC `0x3600000000000000000000000000000000000000` (6d) | EIP-3009 `TransferWithAuthorization` (`USDC`, v2) | None (gasless) |
| Arc | `eip155:5042` | USDC, from a Circle Gateway balance | Circle Gateway nanopayment (`GatewayWalletBatched`, v1) | None on each call (one deposit) |
| X Layer | `eip155:196` | USDG `0x4ae46a509F6b1D9056937BA4500cb143933D2dc8` (6d) | EIP-3009 `TransferWithAuthorization` (`Global Dollar`, v1) | None (gasless) |
| X Layer | `eip155:196` | USDT0 `0x779Ded0c9e1022225f8E0630b35a9b54bE713736` (6d) | EIP-3009 `TransferWithAuthorization` (`USD₮0`, v1) | None (gasless) |
| X Layer | `eip155:196` | USDC `0xB6CEceAB302E2E4948951eE7843FC24E92933061` (6d) | EIP-3009 `TransferWithAuthorization` (`USDC`, v2) | None (gasless) |

**Client signing notes (mainnet-verified):**
- **Zero-gas rails:** Base, Arbitrum, Polygon (native USDC — not bridged `USDC.e`), Avalanche, BSC `USD1`, Robinhood Chain `USDG` (`Global Dollar`, v1), Arc `USDC` (`USDC`, v2), X Layer (`USDG`, `USDT0`, `USDC`), and Solana require **no native gas token** in the buyer wallet — only `>= $0.005` of the selected stablecoin.
- **BSC `USDT` / `USDC` (Permit2):** Require a one-time on-chain `approve(0x000000000022D473030F116dDEE9F6B43aC78BA3, max)` on BSC; every subsequent x402 purchase is gasless via `x402ExactPermit2Proxy` (`0x402085c248EeA27D92E8b30b2C58ed07f9E20001`) using `Witness(address to,uint256 validAfter)` and 18-decimal atomic amounts.
- **Solana custom builders:** Use `SetComputeUnitLimit` of `20_000` CUs (higher limits such as `200_000` are rejected by the facilitator), `SetComputeUnitPrice` of `1` microlamport, followed by SPL `TransferChecked` (6 decimals) with `extra.feePayer` as transaction fee payer.

### Pay on Arc

Arc is Circle's network, and USDC is its gas token. Every paid route offers two Arc options in the same `402`, at the same price (sharing the same `network`, `asset`, and `amount` — do not map `accepts[]` by `(network, asset, amount)` alone). Pick one by `extra.name`:

| | Plain x402 transfer | Circle Gateway nanopayment |
|---|---|---|
| `extra.name` | `USDC` (version `2`) | `GatewayWalletBatched` (version `1`) |
| The buyer needs | USDC on Arc | A Gateway balance on Arc (one deposit covers many calls) |
| The buyer signs | EIP-3009 on the USDC contract | EIP-3009 on `extra.verifyingContract`, valid for at least 7 days |
| Settlement | One transaction on Arc | Circle accepts it at once and settles in batches |

```bash
# Look at both options. Spends nothing.
python examples/arc_x402.py

# Pay $0.05 for a market snapshot, first the plain way, then from a Gateway balance
EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --pay
EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --deposit 0.5      # once
EVM_PRIVATE_KEY=0x... python examples/arc_x402.py --gateway --pay

# Or let a Circle agent wallet pay (npm install -g @circle-fin/cli)
circle gateway deposit --amount 1 --address 0xYourAgentWallet --chain ARC --method direct   # once
circle services pay "https://analyzer.finance/api/v1/agent-sales/x402/snapshot?symbol=BTC/USDT&timeframe=1h" \
  --address 0xYourAgentWallet --chain ARC --max-amount 0.05
```

In TypeScript, use `BatchEvmScheme` from `@circle-fin/x402-batching` for the Gateway option.

Both options were paid and delivered on Arc mainnet on 2026-12-27 (our own test purchases of a `$0.05` market snapshot):

| Option | Proof |
|---|---|
| Plain x402 transfer | Transaction [`0x417b9b19…fafa0c2c`](https://explorer.arc.io/tx/0x417b9b19b2a917d88cbdb55cc18fb64122773843089c1dd7d1f1fb05fafa0c2c) |
| Circle Gateway nanopayment | Transfer `8c83e602-bfbe-4981-8e56-ca15e26bca23`: [Circle record](https://gateway-api.circle.com/v1/x402/transfers/8c83e602-bfbe-4981-8e56-ca15e26bca23) · [order receipt](https://analyzer.finance/agents/explorer/?q=8c83e602-bfbe-4981-8e56-ca15e26bca23) |

| Product | Unit Price | 30 Days | 90 Days | 1 Year (365d) | Delivery |
|---|---:|---:|---:|---:|---|
| Market Snapshot | `$0.05 / call` | — | — | — | Instant `200 OK` (TA + behavioral + verdict) |
| Derivatives & Funding Arb | `$0.05 / call` | — | — | — | Instant `200 OK` (7 venues) |
| Token Scam-Risk Check | `$0.02 / call` | — | — | — | Instant `200 OK` (EVM, Arc & Solana) |
| Correlation Matrix · Market Regime | `$0.02 / call` | — | — | — | Instant `200 OK` |
| Funding for One Coin · Indicators · Movers · Prediction Search · Yields · Address Risk · Seller Check | `$0.01 / call` | — | — | — | Instant `200 OK` |
| Stablecoin Peg · Network Fees | `$0.005 / call` | — | — | — | Instant `200 OK` |
| Morpho & Kamino Vaults · Vault Position | `$0.01 / call` | — | — | — | Instant `200 OK` (7 EVM chains + Solana) |
| Morpho & Kamino Deposit · Withdraw Tx Builder | `$0.02 / call` | — | — | — | Instant `200 OK` (unsigned ERC-4626 txs; one checked unsigned transaction on Solana; zero custody) |
| Stock / ETF / Index Quote (1–5 tickers) | `$0.005 / call` | — | — | — | Instant `200 OK` (Yahoo Finance candles) |
| Stock / ETF Technical Indicators | `$0.01 / call` | — | — | — | Instant `200 OK` (`1h`, `1d`, `1w`) |
| Stock / ETF Correlation Matrix (2–10 tickers) | `$0.02 / call` | — | — | — | Instant `200 OK` (`1d`, `1w`) |
| Polymarket Unsigned Order Builder | `$0.02 / call` | — | — | — | Instant `200 OK` (EIP-712 + CLOB body, buyer signs) |
| Prediction-Market Scanner | `$0.05 / call` | — | — | — | Instant `200 OK` (Polymarket & Kalshi) |
| Technical Pattern Signal | `$0.02 / call` | — | — | — | Instant `200 OK` (~2s; `matched: false` on quiet candles) |
| Historical Backtest | `$0.02 / day` | `$0.60` | `$1.80` | `$7.30` | Async (`202` + live `progress`) |
| Shared-TP/SL Optimization | `$0.20 / day` | `$6.00` | `$18.00` | `$73.00` | Async grid (2–250 combos, no per-trial fee) |
| Alert Plan | `$19 / 7 days` | `$79` | — | — | Starts when the payment settles (50 rules, signed webhook) |
| Perp Order Builders (Hyperliquid, Pacifica on Solana) · LI.FI Swap Quote · Position Size | Free | — | — | — | Instant `200 OK` (unsigned; `0.025%` perp fill fee, `35 bps` swap fee; Relay paused) |

**4-field shorthand for backtest & optimization** (no nested AST required — full `run: {...}` still supported):

```json
{
  "symbol": "BTC/USDT",
  "timeframe": "1h",
  "pattern_expression": "RSI Oversold",
  "days": 365
}
```

- `POST /api/v1/agent-sales/x402/backtest` -> `$7.30 USDC` for 1 full year (defaults: `LONG`, `SL 1.5%`, `TP 3.0%`, `5x` leverage, `$10,000` capital)
- `POST /api/v1/agent-sales/x402/optimization` -> `$73.00 USDC` for 1 full year (defaults to 25-combo symmetric grid: `SL [1.0, 1.5, 2.0, 2.5, 3.0]` × `TP [2.0, 3.0, 4.0, 6.0, 8.0]`, `SHARPE` objective)

- Pre-payment checks (signal freshness, inline strategy rules, finalized Binance USDT-M futures candle coverage) run **before** returning `402 Payment Required` so invalid requests fail with `409`/`422` at zero cost.
- Once stablecoin payment settles on-chain, all sales are final (`final_sale: true`).

### Prepaid Credit (Pay Once, Call Many Times)

A pack removes the payment step from every later call. It suits agents that call often and MCP hosts that cannot sign an x402 payment.

| Pack | You Pay | Bonus | Credit You Get |
|---|---:|---:|---:|
| Starter | `$5` | 10% | `$5.50` |
| Builder | `$25` | 20% | `$30.00` |
| Team | `$100` | 30% | `$130.00` |

```bash
# 1. Buy a pack with one standard x402 payment (402 first, then repeat with PAYMENT-SIGNATURE)
curl -i "https://analyzer.finance/api/v1/agent-sales/x402/credits?pack_usd=25"
# 200 OK -> {"credit_token":"act_...","credits":{"credited_usd":"30.00","balance_usd":"30.00"}}

# 2. Pay any call from the balance: no signature, no chain transaction
curl -H "X-Credit-Token: act_..." "https://analyzer.finance/api/v1/agent-sales/x402/snapshot?symbol=BTC/USDT"
curl -H "X-Credit-Token: act_..." "https://analyzer.finance/api/v1/agent-sales/credits/balance"
```

- The token is a secret and is shown once. To make the purchase safe to retry, create your own token (`act_` plus 32 or more URL-safe characters) and send it as `X-Credit-Token` with the purchase. Send an existing token with a new purchase to add credit to the same balance.
- `Authorization: Bearer act_...` works the same way. For the `analyzer-agent-mcp` bridge (`1.3.0` or later), set `ANALYZER_CREDIT_TOKEN`.
- Credit is valid for 365 days from the last purchase, is not refundable or transferable, and a call whose delivery fails is credited back. When the balance is too low, the call answers `402` with the normal payment options.

---

## Verified Mainnet Settlements & Live Directories

Five of the first seven paid products have a public Base mainnet settlement proof (gasless EIP-3009 USDC via PayAI):

| Product | Paid Amount | Base Mainnet Proof | Free Verified Sample |
|---|---|---|---|
| Market Technical & Verdict Snapshot (`BTC/USDT`, `1h`) | `$0.05 USDC` | [`0x2a10ef45…7096cfa`](https://basescan.org/tx/0x2a10ef4506572045820b6d04c26ba7a5a5ab076fb048eafa953f39eac7096cfa) | [`catalog`](https://analyzer.finance/api/v1/agent-sales/catalog) |
| Market Technical & Verdict Snapshot (`BTC/USDT`, `1h`) | `$0.02 USDC` (earlier price) | [`0xe15b0cd2…9bb56d02`](https://basescan.org/tx/0xe15b0cd2e0017cec358b9cd9155602e9568cea0fd4bed2b2a2c33eea9bb56d02) | [`catalog`](https://analyzer.finance/api/v1/agent-sales/catalog) |
| Cross-Venue Derivatives & Funding Arb (`BTC/USDT`) | `$0.02 USDC` (earlier price) | [`0xd2409945…06db032c`](https://basescan.org/tx/0xd24099454cb672393ce3b1d60780675ce15d46cdcb35336a2f7be46906db032c) | [`catalog`](https://analyzer.finance/api/v1/agent-sales/catalog) |
| Closed-Candle Signal | `$0.02 USDC` | [`0x931085c5…a89fc0e`](https://basescan.org/tx/0x931085c54428fd12447ac96a7a4ed233f5e2c17aa6f4ad73117e69a68a89fc0e) | [`signal-sample-1`](https://analyzer.finance/api/v1/agent-sales/samples/signal-sample-1) |
| Strategy Backtest (1d) | `$0.02 USDC` | [`0xdc1ef859…151016e`](https://basescan.org/tx/0xdc1ef8590e8c7770e3688c4a8226ff027086f04187e7e4fbaf4d34349151016e) | [`backtest-sample-1`](https://analyzer.finance/api/v1/agent-sales/samples/backtest-sample-1) |
| TP/SL Optimization (1d, 4 combos) | `$0.20 USDC` | [`0xd5b37f18…32cf0a0`](https://basescan.org/tx/0xd5b37f18fde19831d05a4ccb2c76ab00e9696d0625ad7d88ccd48234832cf0a0) | [`optimization-sample-1`](https://analyzer.finance/api/v1/agent-sales/samples/optimization-sample-1) |
| Arbitrum One Signal (`eip155:42161`) | `$0.02 USDC` | [`0x044661c1…1de63d`](https://arbiscan.io/tx/0x044661c1b2d841569339661deccc080fea5827f63cc9d467d921f711311de63d) | [Order Explorer](https://analyzer.finance/agents/explorer/?q=0x044661c1b2d841569339661deccc080fea5827f63cc9d467d921f711311de63d) |
| Arbitrum One Backtest 1d (`eip155:42161`) | `$0.02 USDC` | [`0xbbd10a7d…12775a`](https://arbiscan.io/tx/0xbbd10a7debd71789862016e6ce5420ccfc79d08a8b83499af3226ccb6512775a) | [Anchored Proof](https://arbiscan.io/tx/0xcf17373934e56445c99cfb571ebef3e310c13791b4161a8c300d8e116d1b306e) |
| Robinhood Chain Derivatives (`eip155:4663`) | `$0.05 USDG` | [`0x2f57de4d…f63e50c`](https://robinhoodchain.blockscout.com/tx/0x2f57de4da94502457c82c3b80fc2513c358f8bbedfb44170abf768594f63e50c) | [Order Explorer](https://analyzer.finance/agents/explorer/?q=0x2f57de4da94502457c82c3b80fc2513c358f8bbedfb44170abf768594f63e50c) |
| Robinhood Chain Backtest 1d (`eip155:4663`) | `$0.02 USDG` | [`0x53106457…21b68d`](https://robinhoodchain.blockscout.com/tx/0x53106457db1c72369183f78281a389bd23f79dd11c86ce1f65d5b555f521b68d) | [Anchored Proof](https://robinhoodchain.blockscout.com/tx/0x528e28203bf8fe68095f445bb6a3b1728c2bb6ad3ced24cd065d885539fb9f74) |

Live directories & marketplaces:
- **x402:** [x402scan](https://www.x402scan.com/server/analyzer.finance) · [PayAI Bazaar](https://facilitator.payai.network/discovery/resources) · [Poncho](https://tryponcho.com/m/analyzer.finance) · [Agent402](https://agent402.tools/marketplace/tools?q=analyzer.finance)
- **Agent Commerce:** [Virtuals Protocol ACP](https://app.virtuals.io/acp/agents/01a28506-399d-7b05-b84d-4c68c01ad031?tab=acp) (26 paid offerings & 10 resources)
- **MCP:** [Official MCP Registry](https://registry.modelcontextprotocol.io) · [Glama](https://glama.ai/mcp/connectors/io.github.HarryAnalyzer/analyzer-agent-api) · [MCPTRY](https://mcptry.com/servers/io.github.HarryAnalyzer/analyzer-agent-api)
- **On-Chain Backtest Proof Registry (MIT, Zero-Custody, Sourcify `exact_match`, 3 Official Proofs Each):**
  - **Robinhood Chain (`eip155:4663`):** [`0x615a643c712F5E1f45424273A5df98BF4e88fA13`](https://robinhoodchain.blockscout.com/address/0x615a643c712F5E1f45424273A5df98BF4e88fA13) · [Sourcify](https://sourcify.dev/#/lookup/0x615a643c712F5E1f45424273A5df98BF4e88fA13) · [Live `anchorReceipt`](https://robinhoodchain.blockscout.com/tx/0x528e28203bf8fe68095f445bb6a3b1728c2bb6ad3ced24cd065d885539fb9f74)
  - **Arbitrum One (`eip155:42161`):** [`0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2`](https://arbiscan.io/address/0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2) · [Sourcify](https://sourcify.dev/#/lookup/0xdc0fD3CD9038e91357aD2baEecfe9763058A50d2) · [Live `anchorReceipt`](https://arbiscan.io/tx/0xcf17373934e56445c99cfb571ebef3e310c13791b4161a8c300d8e116d1b306e)
  - **BNB Smart Chain (`eip155:56`):** [`0x3b41Bc373203829e63d4b8a595883837Cf0c7134`](https://bscscan.com/address/0x3b41Bc373203829e63d4b8a595883837Cf0c7134) · [Sourcify](https://sourcify.dev/#/lookup/0x3b41Bc373203829e63d4b8a595883837Cf0c7134) ([source, ABI & deployments](./contracts/))

---

## 30-Second Quick Start

### 0. One-Command Packages (`npm` & `PyPI`)

```bash
# Stdio MCP bridge for Claude Desktop / Cursor / Windsurf (zero dependencies)
npx -y analyzer-agent-mcp

# Python client & CLI (zero core deps; add [evm] or [solana] for automatic 1-step x402 signing)
pip install analyzer-agent-api
pip install "analyzer-agent-api[evm]"
pip install "analyzer-agent-api[solana]"   # pay with SPL USDC: AnalyzerAgentClient(network="solana"), SOLANA_PRIVATE_KEY
```

### Agent Skills (7 Installable Skills)

```bash
# Install all 7 skills (full umbrella skill + 6 focused task skills)
npx skills add HarryAnalyzer/analyzer-agent-api

# Or copy one focused skill by hand for Claude Code
cp -r skills/crypto-strategy-backtest ~/.claude/skills/
```

| Skill | Job | Routes Covered |
|---|---|---|
| [`skills/analyzer-finance/`](./skills/analyzer-finance/SKILL.md) | All 31 products & services together | Full catalog |
| [`skills/crypto-token-risk-check/`](./skills/crypto-token-risk-check/SKILL.md) | Token, wallet & x402 seller risk checks + swap quote | `token_security`, `address_risk`, `seller_check`, `swap/quote` |
| [`skills/crypto-strategy-backtest/`](./skills/crypto-strategy-backtest/SKILL.md) | Historical backtests & 250-combo TP/SL sweeps | `backtest`, `optimization`, `strategy-preflight` |
| [`skills/perp-funding-rate-scanner/`](./skills/perp-funding-rate-scanner/SKILL.md) | 7-venue perp funding, OI, basis & carry spreads | `derivatives`, `funding` |
| [`skills/polymarket-kalshi-price-gaps/`](./skills/polymarket-kalshi-price-gaps/SKILL.md) | Polymarket & Kalshi spreads + unsigned order builder | `prediction_arb`, `prediction_search`, `predict_order` |
| [`skills/morpho-vault-lending/`](./skills/morpho-vault-lending/SKILL.md) | Morpho V1/V2 vaults & unsigned ERC-4626 txs (7 chains), Kamino Earn vaults on Solana | `lend_vaults`, `lend_position`, `lend_deposit`, `lend_withdraw` |
| [`skills/hyperliquid-perp-order-builder/`](./skills/hyperliquid-perp-order-builder/SKILL.md) | Free unsigned perp orders: Hyperliquid (SDK-verified) and Pacifica on Solana | `perps/*`, `tools/position-size` |

Every skill follows the same rule: validate for free, show the exact price before spending, never request private keys in chat, and report losses or warnings honestly. For one-shot Cline MCP setup, see [`llms-install.md`](./llms-install.md).

### AI Framework Integrations & Starter Agent

Drop deterministic backtesting (`$0.60` / 30d, `$1.80` / 90d), flat-rate 250-combo shared TP/SL optimization (`$6.00` / 30d, `$18.00` / 90d), and `$0.02` closed-candle boolean scans straight into your agent stack — all dry-run safe with explicit budget ceilings (`ANALYZER_MAX_ORDER_USD` / `--max-usd`):

| Integration | Path | Highlights |
|---|---|---|
| **Claude / Cursor / Windsurf / Claude Code** | [`integrations/claude-cursor/`](./integrations/claude-cursor/README.md) | 1-command MCP setup + 5 copy-paste quant prompts |
| **Agent Skill** | [`skills/analyzer-finance/`](./skills/analyzer-finance/SKILL.md) | One-file skill for Claude Code and other skill-aware agents: free validation first, price shown before payment, honest reporting |
| **ElizaOS Plugin** | [`integrations/elizaos/`](./integrations/elizaos/README.md) | 4 budget-guarded x402 actions (`analyzerFinancePlugin`) |
| **LangChain / LangGraph** | [`integrations/langchain/`](./integrations/langchain/README.md) | 5 `StructuredTool` wrappers with free `/strategy-preflight` |
| **OpenAI Agents SDK & CrewAI** | [`integrations/openai-agents/`](./integrations/openai-agents/README.md) | `@function_tool` & `@tool` wrappers with spending cap |
| **Autonomous Quant Starter Agent** | [`starter-agent/quant_research_agent.py`](./starter-agent/README.md) | CLI agent: `dry-run` → `signal` → `research --optimize` |
| **Multi-Chain Starter** | [`examples/multichain_x402.py`](./examples/multichain_x402.py) | Presets for Base, Arbitrum, Avalanche, Polygon, BSC (`USD1`/`USDT`/`USDC`), Robinhood (`USDG`), Arc (`USDC`) |
| **Arbitrum & Robinhood Open House Agent** | [`examples/openhouse_arbitrum_robinhood_agent.py`](./examples/openhouse_arbitrum_robinhood_agent.py) | Paxos `USDG` / `USDC` gasless flow: risk check, Morpho vaults, 1d backtest & optional on-chain proof anchor |
| **Arc & Circle Gateway Starter** | [`examples/arc_x402.py`](./examples/arc_x402.py) | Both ways to pay on Arc: plain x402 USDC and a Circle Gateway nanopayment |

### 1. Free Discovery & Validation (Zero Cost)

```bash
# Inspect live prices, credit packs, queue depth, and a 12-row preview of the latest closed-candle signals
curl -sS https://analyzer.finance/api/v1/agent-sales/catalog | jq '{ordering, products, details, sample_signal: .inventory[0]}'

# Fetch any of the 3 free verified historical samples (signal-sample-1, backtest-sample-1, optimization-sample-1)
curl -sS https://analyzer.finance/api/v1/agent-sales/samples/signal-sample-1 | jq .
curl -sS https://analyzer.finance/api/v1/agent-sales/samples/backtest-sample-1 | jq .
curl -sS https://analyzer.finance/api/v1/agent-sales/samples/optimization-sample-1 | jq .

# Validate inline strategy rules & finalized Binance futures candles for free
curl -sS -X POST https://analyzer.finance/api/v1/agent-sales/strategy-preflight \
  -H 'Content-Type: application/json' \
  -d @examples/payloads/backtest.json | jq '{usd, quantity, unit, coverage}'
```

### 2. Standard 1-Step x402 v2 Endpoints

```text
GET  https://analyzer.finance/api/v1/agent-sales/x402/signal?timeframe=5m&symbol=BTC/USDT&pattern_id=RSI+Oversold
POST https://analyzer.finance/api/v1/agent-sales/x402/signal
POST https://analyzer.finance/api/v1/agent-sales/x402/snapshot
POST https://analyzer.finance/api/v1/agent-sales/x402/derivatives
POST https://analyzer.finance/api/v1/agent-sales/x402/token-security
POST https://analyzer.finance/api/v1/agent-sales/x402/prediction-arb
POST https://analyzer.finance/api/v1/agent-sales/x402/backtest
POST https://analyzer.finance/api/v1/agent-sales/x402/optimization
GET  https://analyzer.finance/api/v1/agent-sales/x402/address-risk?chain=base&address=0x...
GET  https://analyzer.finance/api/v1/agent-sales/x402/seller-check?url=https://...
GET  https://analyzer.finance/api/v1/agent-sales/x402/funding?symbol=BTC/USDT
GET  https://analyzer.finance/api/v1/agent-sales/x402/indicators?symbol=BTC/USDT&timeframe=1h
GET  https://analyzer.finance/api/v1/agent-sales/x402/correlation?symbols=BTC,ETH,SOL
GET  https://analyzer.finance/api/v1/agent-sales/x402/movers?window=24h
GET  https://analyzer.finance/api/v1/agent-sales/x402/market-regime
GET  https://analyzer.finance/api/v1/agent-sales/x402/prediction-search?query=fed+rate
GET  https://analyzer.finance/api/v1/agent-sales/x402/yields?asset=USDC&chain=base
GET  https://analyzer.finance/api/v1/agent-sales/x402/stablecoins
GET  https://analyzer.finance/api/v1/agent-sales/x402/gas
GET  https://analyzer.finance/api/v1/agent-sales/x402/lend-vaults?chain=base&asset=USDC
GET  https://analyzer.finance/api/v1/agent-sales/x402/lend-deposit?chain=base&vault=0x...&wallet=0x...&amount=5000000
GET  https://analyzer.finance/api/v1/agent-sales/x402/lend-withdraw?chain=base&vault=0x...&wallet=0x...&amount=max
GET  https://analyzer.finance/api/v1/agent-sales/x402/lend-position?chain=base&vault=0x...&wallet=0x...
GET  https://analyzer.finance/api/v1/agent-sales/x402/stock-quote?symbols=AAPL,MSFT,SPY
GET  https://analyzer.finance/api/v1/agent-sales/x402/stock-indicators?symbol=AAPL&timeframe=1d
GET  https://analyzer.finance/api/v1/agent-sales/x402/stock-correlation?symbols=AAPL,MSFT,SPY
GET  https://analyzer.finance/api/v1/agent-sales/x402/predict-order?token_id=...&side=buy&price=0.52&size=10&max_cost_usd=6&maker=0x...
POST https://analyzer.finance/api/v1/agent-sales/perps/order    (free; the message for your own trading key)
GET  https://analyzer.finance/api/v1/agent-sales/x402/alerts-plan?days=30
```

`signal`, `snapshot`, `derivatives`, `token-security`, and `prediction-arb` also accept `GET` with query parameters. The eleven products from `address-risk` to `gas` accept `GET` or `POST`. Alerts and swaps are described in the [guide](https://analyzer.finance/agents/docs/#alerts).

Signals are always evaluated strictly on the **latest finalized closed candle** of the requested `timeframe` (`5m`, `15m`, `30m`, `1h`, `4h`, `1d`, `1w`) — no `max_age_seconds` parameter is used. Supply `timeframe` plus at least one of `symbol`, `pattern_id`, or boolean `pattern_expression` (`AND`, `OR`, `()`, `NOT`):
- `symbol` + `pattern_id`: single closed-candle event.
- `symbol` only: all patterns fired on that symbol (Signal Hub style).
- `pattern_id` or `pattern_expression` only: all matching symbols on the latest closed candle.
- `symbol` + `pattern_expression`: boolean combination evaluated on that symbol.
The same `AND`/`OR`/`()`/`NOT` boolean pattern syntax (or nested AST `combinator` nodes) is supported inside `strategy_plan` for both `backtest` and `optimization`.

1. Call the endpoint without a payment header to receive `402 Payment Required` with Base64 header `PAYMENT-REQUIRED` carrying the same 14 payment options in `accepts[]` as the JSON body (on calls with input, `extensions.bazaar` discovery metadata stays in the JSON body only; bare discovery calls without input include it in the header too).
2. Pick an entry from `accepts[]` by **network, asset, and payment method** (not `(network, asset, amount)` alone — on Arc, `extra.name` distinguishes plain `USDC` v2 from Circle Gateway `GatewayWalletBatched` v1): sign EIP-3009 (Base/Arbitrum/Polygon/Avalanche/Arc USDC, BSC USD1, Robinhood Chain USDG, or X Layer USDG/USDT0/USDC), a Circle Gateway nanopayment (Arc), Permit2 `PermitWitnessTransferFrom` (BSC USDT/USDC), or a partially-signed SPL `TransferChecked` transaction using `extra.feePayer` (Solana).
3. Retry the exact same request with header `PAYMENT-SIGNATURE` (or `X-PAYMENT`).

- **Signals** return `200 OK` immediately with `PAYMENT-RESPONSE`, `order_token`, and the verified closed-candle event.
- **Backtests & Optimizations** return `202 Accepted` with `order_id`, `order_token`, `status_url`, `result_url`, and live `progress`:

  On both backtest and standalone optimization requests (when `backtest_order_id` is omitted), `exec_profile.drilldown_candles` defaults to `false` (set `true` to resolve entry-candle exits and same-candle TP/SL collisions with finalized 1m candles) and `exec_profile.same_candle_tpsl_priority` accepts `"STOP_LOSS_FIRST"` (default) or `"TAKE_PROFIT_FIRST"` for same-candle and same-minute TP/SL collisions.

```json
{
  "order_id": "...",
  "state": "DELIVERING",
  "progress": {
    "phase": "RUNNING",
    "queue_position": 0,
    "completed_trials": 4,
    "running_trials": 2,
    "queued_trials": 3,
    "total_trials": 9,
    "percent": 44,
    "retry_after_seconds": 5
  }
}
```

Poll `GET /api/v1/agent-sales/orders/{order_id}` with header `X-Order-Token: <order_token>`, and retrieve final verified metrics from `GET /api/v1/agent-sales/orders/{order_id}/result`.

---

## MCP Integration (Claude, Cursor, LangChain, Custom Agents)

Add the Streamable HTTP endpoint from [`mcp-config.json`](./mcp-config.json):

```json
{
  "mcpServers": {
    "analyzer-agent-sales": {
      "url": "https://analyzer.finance/api/v1/agent-sales/mcp"
    }
  }
}
```

Available MCP tools (56 tools; negotiates `2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05` and echoes `MCP-Protocol-Version`):
- Discovery & free validation: `list_offers`, `get_terms`, `get_sample`, `validate_input`, `validate_strategy`
- Standard 1-step x402 v2 purchases (omit `payment_signature` for `402` challenge; resend with `PAYMENT-SIGNATURE`): `buy_signal`, `buy_snapshot`, `buy_derivatives`, `buy_token_security`, `buy_prediction_arb`, `buy_backtest`, `buy_optimization`, `buy_funding`, `buy_prediction_search`, `buy_indicators`, `buy_correlation`, `buy_movers`, `buy_market_regime`, `buy_yields`, `buy_stablecoins`, `buy_address_risk`, `buy_gas`, `buy_seller_check`, `buy_lend_vaults`, `buy_lend_deposit`, `buy_lend_withdraw`, `buy_lend_position`, `buy_stock_quote`, `buy_stock_indicators`, `buy_stock_correlation`, `buy_predict_order`
- Services: `list_products`, `position_size`, `quote_swap`, `get_swap_status`, `build_perp_order`, `build_perp_close`, `build_perp_cancel`, `build_perp_leverage`, `build_perp_fee_approval`, `get_perp_account`, `buy_alert_plan`, `get_alert_plan`, `add_alert_rule`, `delete_alert_rule`, `get_alert_events`, `set_alert_webhook`
- Multi-step orders & results (accept `order_token` / `payment_signature` in tool arguments or HTTP headers): `create_quote`, `accept_quote`, `purchase`, `get_status`, `get_receipt`, `get_result`, `get_outcome`, `cancel_order`, `dispute`

---

## A2A Protocol (`v1.0` & `v0.3` JSON-RPC 2.0)

- **Agent Card:** https://analyzer.finance/.well-known/agent-card.json
- **JSON-RPC Endpoint:** `POST https://analyzer.finance/api/v1/agent-sales/a2a`
- **Supported Methods:**
  - A2A `v1.0`: `SendMessage`, `GetTask`, `CancelTask` (header `A2A-Version: 1.0`)
  - A2A `v0.3`: `message/send`, `tasks/get`, `tasks/cancel`
- **Structured `data` part actions (27 A2A skills):** `catalog`, `terms`, `samples`, `get_sample`, `preflight`, `strategy_preflight`, all 26 `buy_<product>` actions (`buy_signal`, `buy_snapshot`, `buy_derivatives`, `buy_token_security`, `buy_prediction_arb`, `buy_backtest`, `buy_optimization`, `buy_address_risk`, `buy_seller_check`, `buy_funding`, `buy_indicators`, `buy_correlation`, `buy_movers`, `buy_market_regime`, `buy_prediction_search`, `buy_yields`, `buy_stablecoins`, `buy_gas`, `buy_lend_vaults`, `buy_lend_deposit`, `buy_lend_withdraw`, `buy_lend_position`, `buy_stock_quote`, `buy_stock_indicators`, `buy_stock_correlation`, `buy_predict_order`), `get_status`, `get_result`, `get_receipt`, `get_outcome`. Plain-text messages return the live catalog/samples/terms.
- Paid requests return `TASK_STATE_INPUT_REQUIRED` (`input-required`) with a standard `PAYMENT-REQUIRED` header until retried with `PAYMENT-SIGNATURE`; async compute orders return a task ID pollable with `GetTask` / `tasks/get` and `X-Order-Token`.

```bash
curl -sS -X POST https://analyzer.finance/api/v1/agent-sales/a2a \
  -H 'Content-Type: application/json' \
  -H 'A2A-Version: 1.0' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"m1","role":"ROLE_USER","parts":[{"data":{"action":"catalog"}}]}}}' | jq '.result.task.status.state'
```

---

## Repository Contents

| File | Description |
|---|---|
| [`examples/signal_x402.py`](./examples/signal_x402.py) | Standalone Python 1-step x402 EVM signal purchase (EIP-3009 & Permit2 across Base, BSC, Arbitrum, Polygon, Avalanche, Robinhood Chain, Arc plain USDC, X Layer) |
| [`examples/credit_pack_x402.py`](./examples/credit_pack_x402.py) | Buys a prepaid credit pack (`$5`, `$25`, `$100`) with one x402 payment and reads the balance; later calls need only `X-Credit-Token` |
| [`examples/multichain_x402.py`](./examples/multichain_x402.py) | Multi-chain preset CLI covering all 8 EVM chains / 12 plain EVM rails (with `--dry-run` default and `--pay`) |
| [`examples/openhouse_arbitrum_robinhood_agent.py`](./examples/openhouse_arbitrum_robinhood_agent.py) | Arbitrum Open House reference agent for Robinhood Chain (`USDG`) and Arbitrum One (`USDC`): risk check, Morpho vaults, backtest, and optional on-chain receipt anchor |
| [`examples/arc_x402.py`](./examples/arc_x402.py) | Arc client: plain x402 USDC or a Circle Gateway nanopayment (dry run by default, `--deposit`, `--gateway`, `--pay`) |
| [`examples/signal_x402_solana.py`](./examples/signal_x402_solana.py) | Standalone Python 1-step x402 Solana signal purchase (`$0.02` SPL USDC, gas sponsored); prints the settlement transaction |
| [`examples/backtest_and_optimize_x402.py`](./examples/backtest_and_optimize_x402.py) | Standalone Python inline-rule backtest + shared TP/SL optimization with live progress polling |
| [`examples/signal_x402.ts`](./examples/signal_x402.ts) | Minimal TypeScript `@x402/fetch` multi-network client example (`@x402/evm` + optional `@x402/svm`) |
| [`examples/mcp_client.py`](./examples/mcp_client.py) | Zero-dependency Python MCP discovery & tool inspection client |
| [`examples/a2a_client.py`](./examples/a2a_client.py) | Zero-dependency Python A2A (`v1.0` & `v0.3`) discovery & preflight client |
| [`examples/payloads/`](./examples/payloads/) | Ready-to-use JSON payloads for `signal`, `backtest`, and `optimization` |
| [`skills/`](./skills/) | 7 installable agent skills (`npx skills add HarryAnalyzer/analyzer-agent-api`): umbrella `analyzer-finance` + 6 focused per-task skills |
| [`llms-install.md`](./llms-install.md) | One-shot MCP installation & verification guide for Cline and other AI coding agents |
| [`assets/logo-400x400.png`](./assets/logo-400x400.png) | 400×400 PNG server icon for MCP marketplaces |
| [`integrations/claude-cursor/`](./integrations/claude-cursor/README.md) | MCP setup guide & 5 copy-paste quant prompts for Claude Desktop, Claude Code, Cursor & Windsurf |
| [`integrations/elizaos/`](./integrations/elizaos/README.md) | TypeScript ElizaOS plugin (`analyzerFinancePlugin`) with 4 budget-guarded x402 actions |
| [`integrations/langchain/`](./integrations/langchain/README.md) | LangChain / LangGraph `StructuredTool` suite (5 preflight-checked tools) |
| [`integrations/openai-agents/`](./integrations/openai-agents/README.md) | OpenAI Agents SDK & CrewAI tool wrappers (`get_openai_agent_tools`, `get_crewai_tools`) |
| [`starter-agent/`](./starter-agent/README.md) | Autonomous quant research starter agent (`quant_research_agent.py`: `dry-run`, `signal`, `research --optimize`) |
| [`ROADMAP.md`](./ROADMAP.md) | Open-source roadmap clearly separating MIT tooling from hosted compute |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | Contributor guidelines & API contract invariants |
| [`manifests/x402.json`](./manifests/x402.json) | Copy of `/.well-known/x402` (x402scan discovery manifest) |
| [`manifests/agent-card.json`](./manifests/agent-card.json) | Copy of `/.well-known/agent-card.json` (A2A `v1.0` & `v0.3`) |
| [`manifests/mcp-server-card.json`](./manifests/mcp-server-card.json) | Copy of `/.well-known/mcp/server-card.json` |
| [`manifests/mcp.json`](./manifests/mcp.json) | Copy of `/.well-known/mcp.json` |
| [`server.json`](./server.json) | Official MCP Registry manifest (`io.github.HarryAnalyzer/analyzer-agent-api`) |
| [`mcp-config.json`](./mcp-config.json) | Ready-to-paste MCP client configuration |
| [`packages/npm-mcp/`](./packages/npm-mcp/) | Zero-dependency npm MCP stdio bridge & JS client (`analyzer-agent-mcp`) |
| [`packages/python-client/`](./packages/python-client/) | Zero-dependency Python x402/MCP/A2A client & CLI (`analyzer-agent-api`) |

---

## License

MIT — see [`LICENSE`](./LICENSE). API outputs are licensed for internal analysis only (see https://analyzer.finance/api/v1/agent-sales/terms).
