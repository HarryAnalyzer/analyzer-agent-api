# LangChain / LangGraph Integration

Drop 5 budget-guarded **Analyzer Finance Agent API** tools into any LangChain or LangGraph agent with zero signup and automatic `x402 v2` stablecoin settlement across all 8 EVM chains (Base, BSC, Arbitrum, Polygon, Avalanche, Robinhood Chain, Arc plain USDC, X Layer).

## Install

```bash
pip install "analyzer-agent-api[evm]" langchain-core pydantic
```

## Quick Start

```python
import os
from integrations.langchain.analyzer_tools import get_analyzer_tools

tools = get_analyzer_tools(
    evm_private_key=os.environ["EVM_PRIVATE_KEY"],
    network="eip155:8453",  # Base USDC (or eip155:42161, eip155:56, eip155:137, eip155:43114, eip155:4663, eip155:5042, eip155:196)
    max_order_usd=2.00,     # Hard per-order spending ceiling
)
```

## Tools Provided

| Tool | Cost | Notes |
|---|---|---|
| `analyzer_live_catalog` | Free | Live inventory count, active chains, and pricing |
| `analyzer_validate_strategy` | Free | Full `/strategy-preflight` candle coverage and exact USD quote |
| `analyzer_buy_signal` | `$0.02 / call` | Latest closed candle only; 5 modes + uppercase `AND`/`OR`/`()`/`NOT` (`matched: false` on quiet candles) |
| `analyzer_buy_backtest` | `$0.02 / day` | Runs free preflight first; refuses if quote exceeds `max_order_usd` |
| `analyzer_buy_optimization` | `$0.20 / day` | Flat-rate 2–250 shared TP/SL combos; refuses if quote exceeds `max_order_usd` |
