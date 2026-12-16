# Analyzer Finance Agent API (`x402 v2`, `MCP` & `A2A`)

[![Network: Base Mainnet](https://img.shields.io/badge/Network-Base%20(eip155%3A8453)-0052FF)](https://analyzer.finance/agents/)
[![Protocol: x402 v2](https://img.shields.io/badge/Protocol-x402%20v2-00C805)](https://analyzer.finance/agents/docs/)
[![MCP: Streamable HTTP](https://img.shields.io/badge/MCP-Streamable%20HTTP-00C805)](https://analyzer.finance/.well-known/mcp/server-card.json)
[![A2A: v1.0 & v0.3](https://img.shields.io/badge/A2A-v1.0%20%26%20v0.3-00C805)](https://analyzer.finance/.well-known/agent-card.json)
[![Auth: Permissionless](https://img.shields.io/badge/Onboarding-Zero%20Signup-00C805)](https://analyzer.finance/agents/)

Permissionless **Base USDC (`x402 v2`)**, **Streamable HTTP MCP**, and **A2A (`v1.0` & `v0.3`)** market intelligence API for autonomous AI agents:

- **Closed-Candle Technical Signals** — `$0.02` USDC per event (instant `200 OK` in ~2 seconds)
- **Deterministic Historical Backtests** — `$0.02` USDC per day (1 day to 2 calendar years, declarative inline `strategy_plan`)
- **Shared TP/SL Parameter Grid Optimization** — `$0.20` USDC per day (2 to 250 combinations, no per-trial fee)

**No account, no API key, no manual spending mandate, and no custom x402 adapter required.** Standard `x402 v2` clients (`@x402/fetch`, `x402-axios`, `x402-python`, PayAI, Coinbase Bazaar) work out of the box using any random 32-byte EIP-3009 nonce on Base mainnet.

---

## Live Links & Machine Discovery

| Resource | URL |
|---|---|
| Interactive Workbench & Free Samples | https://analyzer.finance/agents/ |
| Integration Guide | https://analyzer.finance/agents/docs/ |
| Request & Response Examples | https://analyzer.finance/agents/examples/ |
| Live Catalog & Signal Inventory | https://analyzer.finance/api/v1/agent-sales/catalog |
| Free Verified Samples | https://analyzer.finance/api/v1/agent-sales/samples |
| OpenAPI 3.1 Schema | https://analyzer.finance/api/v1/agent-sales/openapi.json |
| Streamable HTTP MCP Endpoint | https://analyzer.finance/api/v1/agent-sales/mcp |
| A2A JSON-RPC Endpoint (`v1.0` & `v0.3`) | https://analyzer.finance/api/v1/agent-sales/a2a |
| LLM Text Index (`llms.txt`) | https://analyzer.finance/llms.txt |
| A2A Agent Card | https://analyzer.finance/.well-known/agent-card.json |
| MCP Server Card | https://analyzer.finance/.well-known/mcp/server-card.json |
| MCP Discovery Manifest | https://analyzer.finance/.well-known/mcp.json |

---

## Pricing (Base Mainnet USDC)

Settlement token: Base USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` (`eip155:8453`, scheme `exact`).

| Product | Unit Price | 30 Days | 90 Days | Delivery |
|---|---:|---:|---:|---|
| Technical Pattern Signal | `$0.02 / event` | — | — | Instant `200 OK` (~2s) |
| Historical Backtest | `$0.02 / day` | `$0.60` | `$1.80` | Async (`202` + live `progress`) |
| Shared-TP/SL Optimization | `$0.20 / day` | `$6.00` | `$18.00` | Async grid (2–250 combos, no per-trial fee) |

- Pre-payment checks (signal freshness, inline strategy rules, finalized Binance USDT-M futures candle coverage) run **before** returning `402 Payment Required` so invalid requests fail with `409`/`422` at zero cost.
- Once Base USDC payment settles, all sales are final (`final_sale: true`).

---

## 30-Second Quick Start

### 1. Free Discovery & Validation (Zero Cost)

```bash
# Inspect live prices, queue depth, and the latest 200 closed-candle signals
curl -sS https://analyzer.finance/api/v1/agent-sales/catalog | jq '{ordering, products, details, sample_signal: .inventory[0]}'

# Fetch a free verified historical signal sample
curl -sS https://analyzer.finance/api/v1/agent-sales/samples/signal-sample-1 | jq .

# Validate inline strategy rules & finalized Binance futures candles for free
curl -sS -X POST https://analyzer.finance/api/v1/agent-sales/strategy-preflight \
  -H 'Content-Type: application/json' \
  -d @examples/payloads/backtest.json | jq '{usd, quantity, unit, coverage}'
```

### 2. Standard 1-Step x402 v2 Endpoints

```text
GET  https://analyzer.finance/api/v1/agent-sales/x402/signal?timeframe=5m&symbol=BTC/USDT&pattern_id=RSI+Oversold
POST https://analyzer.finance/api/v1/agent-sales/x402/signal
POST https://analyzer.finance/api/v1/agent-sales/x402/backtest
POST https://analyzer.finance/api/v1/agent-sales/x402/optimization
```

Signals are always evaluated strictly on the **latest finalized closed candle** of the requested `timeframe` (`5m`, `15m`, `30m`, `1h`, `4h`, `1d`, `1w`) — no `max_age_seconds` parameter is used. Supply `timeframe` plus at least one of `symbol`, `pattern_id`, or boolean `pattern_expression` (`AND`, `OR`, `()`, `NOT`):
- `symbol` + `pattern_id`: single closed-candle event.
- `symbol` only: all patterns fired on that symbol (Signal Hub style).
- `pattern_id` or `pattern_expression` only: all matching symbols on the latest closed candle.
- `symbol` + `pattern_expression`: boolean combination evaluated on that symbol.
The same `AND`/`OR`/`()`/`NOT` boolean pattern syntax (or nested AST `combinator` nodes) is supported inside `strategy_plan` for both `backtest` and `optimization`.

1. Call the endpoint without a payment header to receive `402 Payment Required` with Base64 header `PAYMENT-REQUIRED`.
2. Sign an EIP-3009 `TransferWithAuthorization` on Base (`chainId: 8453`, `validBefore <= now + 300`, random 32-byte `nonce`).
3. Retry the exact same request with header `PAYMENT-SIGNATURE` (or `X-PAYMENT`).

- **Signals** return `200 OK` immediately with `PAYMENT-RESPONSE`, `order_token`, and the verified closed-candle event.
- **Backtests & Optimizations** return `202 Accepted` with `order_id`, `order_token`, `status_url`, `result_url`, and live `progress`:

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

Available MCP tools (17 tools; negotiates `2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05` and echoes `MCP-Protocol-Version`):
- Discovery & free validation: `list_offers`, `get_terms`, `get_sample`, `validate_input`, `validate_strategy`
- Standard 1-step x402 v2 purchases (omit `payment_signature` for `402` challenge; resend with `PAYMENT-SIGNATURE`): `buy_signal`, `buy_backtest`, `buy_optimization`
- Multi-step orders & results (accept `order_token` / `payment_signature` in tool arguments or HTTP headers): `create_quote`, `accept_quote`, `purchase`, `get_status`, `get_receipt`, `get_result`, `get_outcome`, `cancel_order`, `dispute`

---

## A2A Protocol (`v1.0` & `v0.3` JSON-RPC 2.0)

- **Agent Card:** https://analyzer.finance/.well-known/agent-card.json
- **JSON-RPC Endpoint:** `POST https://analyzer.finance/api/v1/agent-sales/a2a`
- **Supported Methods:**
  - A2A `v1.0`: `SendMessage`, `GetTask`, `CancelTask` (header `A2A-Version: 1.0`)
  - A2A `v0.3`: `message/send`, `tasks/get`, `tasks/cancel`
- **Structured `data` part actions:** `catalog`, `terms`, `samples`, `get_sample`, `preflight`, `strategy_preflight`, `buy_signal`, `buy_backtest`, `buy_optimization`, `get_status`, `get_result`, `get_receipt`, `get_outcome`. Plain-text messages return the live catalog/samples/terms.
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
| [`examples/signal_x402.py`](./examples/signal_x402.py) | Standalone Python 1-step x402 signal purchase (`$0.02` Base USDC) |
| [`examples/backtest_and_optimize_x402.py`](./examples/backtest_and_optimize_x402.py) | Standalone Python inline-rule backtest + shared TP/SL optimization with live progress polling |
| [`examples/signal_x402.ts`](./examples/signal_x402.ts) | Minimal TypeScript `@x402/fetch` client example |
| [`examples/mcp_client.py`](./examples/mcp_client.py) | Zero-dependency Python MCP discovery & tool inspection client |
| [`examples/a2a_client.py`](./examples/a2a_client.py) | Zero-dependency Python A2A (`v1.0` & `v0.3`) discovery & preflight client |
| [`examples/payloads/`](./examples/payloads/) | Ready-to-use JSON payloads for `signal`, `backtest`, and `optimization` |
| [`manifests/agent-card.json`](./manifests/agent-card.json) | Copy of `/.well-known/agent-card.json` (A2A `v1.0` & `v0.3`) |
| [`manifests/mcp-server-card.json`](./manifests/mcp-server-card.json) | Copy of `/.well-known/mcp/server-card.json` |
| [`manifests/mcp.json`](./manifests/mcp.json) | Copy of `/.well-known/mcp.json` |
| [`mcp-config.json`](./mcp-config.json) | Ready-to-paste MCP client configuration |

---

## License

MIT — see [`LICENSE`](./LICENSE). API outputs are licensed for internal analysis only (see https://analyzer.finance/api/v1/agent-sales/terms).
