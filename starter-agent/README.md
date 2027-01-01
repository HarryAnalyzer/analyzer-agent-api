# Autonomous Quant Research Starter Agent

A ready-to-run Python CLI agent that discovers live closed-candle inventory, validates inline boolean `strategy_plan` rules for free, enforces a hard `--max-usd` spending ceiling, buys verified signals or backtests via `x402 v2`, and conditionally triggers a shared TP/SL grid optimization (`2–250` combos at flat `$0.20/day`).

## 60-Second Quick Start

```bash
pip install "analyzer-agent-api[evm]"       # pay on an EVM network
pip install "analyzer-agent-api[solana]"    # pay on Solana (SPL USDC)
```

### 1. Free Dry-Run (`$0.00` spent — safe default)

Checks live catalog, active chains, finalized Binance futures candle coverage, and exact USD quotes for both backtest and optimization:

```bash
python starter-agent/quant_research_agent.py \
  --mode dry-run \
  --symbol BTC/USDT \
  --timeframe 15m \
  --days 30
```

### 2. Live Closed-Candle Signal or Market-Wide Boolean Scan (`$0.02`)

```bash
# Scan all Binance USDT-M futures symbols on the latest closed 15m candle
EVM_PRIVATE_KEY=0x... python starter-agent/quant_research_agent.py \
  --mode signal \
  --network eip155:8453 \
  --symbol "" \
  --timeframe 15m \
  --expression "RSI Oversold AND Bullish Engulfing"
```

### 3. Backtest → Conditional Shared TP/SL Optimization

Runs a deterministic backtest first, verifies the profit factor (`--min-pf`) and drawdown (`--max-dd`) gates, confirms combined USD cost fits `--max-usd`, and then executes a 16-combination symmetric TP/SL sweep:

```bash
EVM_PRIVATE_KEY=0x... python starter-agent/quant_research_agent.py \
  --mode research \
  --network eip155:8453 \
  --symbol BTC/USDT \
  --timeframe 15m \
  --days 30 \
  --optimize \
  --min-pf 1.0 \
  --max-dd 25 \
  --max-usd 7.00
```

Supported `--network` values: `eip155:8453` (Base), `eip155:42161` (Arbitrum), `eip155:56` (BSC), `eip155:137` (Polygon), `eip155:43114` (Avalanche), `eip155:4663` (Robinhood Chain), `eip155:5042` (Arc, plain USDC), `eip155:196` (X Layer), and `solana` (Solana mainnet, SPL USDC).

### 4. Pay on Solana

Set `SOLANA_PRIVATE_KEY` to the Base58 text of the keypair and pass `--network solana`. The wallet needs USDC only: the payment facilitator pays the Solana network fee. `SOLANA_RPC_URL` is optional (the public mainnet RPC is the default; it is used for one `getLatestBlockhash` call).

```bash
SOLANA_PRIVATE_KEY=<base58 keypair> python starter-agent/quant_research_agent.py \
  --mode signal \
  --network solana \
  --symbol "" \
  --timeframe 15m \
  --expression "RSI Oversold AND Bullish Engulfing"
```

The same builder as a single file, without the client package: [`../examples/signal_x402_solana.py`](../examples/signal_x402_solana.py).
