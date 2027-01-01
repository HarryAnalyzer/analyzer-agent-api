# Claude Desktop, Claude Code, Cursor & Windsurf Integration (MCP)

Connect your AI coding and research workspace to **56 live Analyzer Finance tools** with zero signup, zero API key, and pay-per-call stablecoin settlement (`x402 v2` across 9 mainnet chains).

- **Closed-Candle Technical Signals:** `$0.02 / call` (instant `200 OK`, 5 scan modes + boolean `AND`/`OR`/`()`/`NOT`; `matched: false` on quiet candles)
- **Historical Strategy Backtests:** `$0.02 / day` (`$0.60` for 30 days, `$1.80` for 90 days, up to 2 years)
- **Shared TP/SL Grid Optimization:** `$0.20 / day` (`$6.00` for 30 days, `$18.00` for 90 days, **2 to 250 combinations at the flat daily rate**)

---

## 1. One-Command MCP Setup

### Option A — Stdio Bridge (`npx`, zero dependencies)

Add to `claude_desktop_config.json`, `.cursor/mcp.json`, or Windsurf MCP config:

```json
{
  "mcpServers": {
    "analyzer-finance": {
      "command": "npx",
      "args": ["-y", "analyzer-agent-mcp"]
    }
  }
}
```

### Option B — Direct Streamable HTTP (no local process)

```json
{
  "mcpServers": {
    "analyzer-finance": {
      "url": "https://analyzer.finance/api/v1/agent-sales/mcp"
    }
  }
}
```

### Option C — Claude Code CLI

```bash
# Direct Streamable HTTP
claude mcp add --transport http analyzer-finance https://analyzer.finance/api/v1/agent-sales/mcp

# Or stdio bridge via npx
claude mcp add analyzer-finance -- npx -y analyzer-agent-mcp
```

---

## 2. Five Copy-Paste Quant Prompts

### Prompt 1 — Free Strategy Validation Before Spending a Cent
> Use the `analyzer-finance` MCP tools. First call `list_offers` and `get_sample` to confirm live closed-candle availability and active networks. Then build an inline `strategy_plan` for `BTC/USDT` `15m` long entries matching `RSI Oversold AND (MACD Bullish Crossover OR Bullish Engulfing)` with fixed `1.5%` stop-loss, `3.0%` take-profit, `5x` leverage, `drilldown_candles: false` (or `true` for finalized 1m intrabar resolution), and `same_candle_tpsl_priority: "STOP_LOSS_FIRST"` (or `"TAKE_PROFIT_FIRST"`). Call `validate_strategy` over the last 30 completed UTC days and report the candle coverage and exact USD price for both backtest and optimization. Do not purchase anything yet.

### Prompt 2 — 30-Day Deterministic Strategy Backtest (`$0.60`)
> Using `analyzer-finance`, run `validate_strategy` first for a 30-day `SOL/USDT` `1h` backtest using `strategy_plan` long condition `RSI Oversold AND NOT RSI Overbought`, shared `stop_loss: 2.0%`, `take_profit: 4.0%`, `fee_pct: 0.04`, `fill_rule: "INTRABAR_OHLC"`, `drilldown_candles: false`, and `same_candle_tpsl_priority: "STOP_LOSS_FIRST"`. Show me the exact USD quote from preflight, then prepare the `buy_backtest` x402 v2 challenge so I can sign and execute it on Base (`eip155:8453`). Once delivered, summarize Sharpe, Sortino, Profit Factor, Win Rate, Max Drawdown, Total Return, and trade count honestly.

### Prompt 3 — 90-Day Flat-Rate 250-Combo TP/SL Optimization (`$18.00` vs `$0.02` signals)
> Using `analyzer-finance`, validate a 90-day `BTC/USDT` `15m` grid optimization (flat `$0.20/day`, no per-trial fee) testing symmetric shared `risk_plan.stop_loss.value` (`[0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0]`) and `risk_plan.take_profit.value` (`[1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0]`) with objective `SHARPE`, `constraints: {"min_trades": 15, "max_drawdown_pct": 25}`, `exec_profile.drilldown_candles: false` (opt-in `true`), and `exec_profile.same_candle_tpsl_priority: "STOP_LOSS_FIRST"` (or `"TAKE_PROFIT_FIRST"`). Confirm we use shared TP/SL only (never separate long/short values), check exact price via `validate_strategy`, and prepare `buy_optimization`.

### Prompt 4 — Market-Wide Boolean Signal Scan (`$0.02`)
> Using `analyzer-finance`, call `validate_input` and then prepare `buy_signal` for `timeframe: "15m"`, `market: "binance_futures"`, and `pattern_expression: "RSI Oversold AND Bullish Engulfing"` with no `symbol` so we scan every Binance USDT-M futures symbol on the latest finalized closed candle. Remember: never pass `max_age_seconds` and keep boolean operators uppercase (`AND`, `OR`, `NOT`).

### Prompt 5 — Post-Trade Next-Candle Outcome Audit (Free After Purchase)
> Using `analyzer-finance`, call `get_outcome` and `get_receipt` for order `<ORDER_ID>` with `order_token: "<ORDER_TOKEN>"`. Compare the delivered signal against the next finalized candle outcome and verify the SHA-256 `result_digest`.

---

## 3. Protocol Notes

- **Discovery & Validation (Free):** `list_offers`, `get_terms`, `get_sample`, `validate_input`, `validate_strategy`
- **1-Step x402 Purchases:** `buy_signal`, `buy_backtest`, `buy_optimization` (omit `payment_signature` to receive the `402` challenge, then retry with a signed `PAYMENT-SIGNATURE`)
- **Order Recovery & Audits:** `create_quote`, `accept_quote`, `purchase`, `get_status`, `get_receipt`, `get_result`, `get_outcome`, `cancel_order`, `dispute`
- **Usage Terms:** Outputs are licensed for internal analysis only. Pre-payment checks reject invalid inputs with `409`/`422` before any `402` charge; all settled on-chain sales are final.
