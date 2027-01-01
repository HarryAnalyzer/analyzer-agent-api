# OpenAI Agents SDK & CrewAI Integration

Zero-signup, budget-guarded **Analyzer Finance Agent API** tools for both **OpenAI Agents SDK** (`get_openai_agent_tools`) and **CrewAI** (`get_crewai_tools`).

## Install

```bash
pip install "analyzer-agent-api[evm]"
# Install your chosen framework:
pip install openai-agents
# or
pip install crewai
```

## Configure Environment

```bash
export EVM_PRIVATE_KEY=0x...         # Buyer wallet with stablecoins
export X402_NETWORK=eip155:8453      # Base, BSC (eip155:56), Arbitrum (eip155:42161), Polygon (eip155:137), Avalanche (eip155:43114), Robinhood (eip155:4663), Arc (eip155:5042), X Layer (eip155:196)
export ANALYZER_MAX_ORDER_USD=2.00   # Hard per-order spending ceiling
```

## Usage — OpenAI Agents SDK

```python
from agents import Agent, Runner
from integrations.openai_agents.analyzer_tools import get_openai_agent_tools

quant_agent = Agent(
    name="QuantResearcher",
    instructions="Always call analyzer_validate_strategy before paying for a backtest or optimization.",
    tools=get_openai_agent_tools(),
)
```

## Usage — CrewAI

```python
from crewai import Agent
from integrations.openai_agents.analyzer_tools import get_crewai_tools

researcher = Agent(
    role="Crypto Quant Researcher",
    goal="Validate and optimize Binance USDT-M futures strategies within strict budgets",
    backstory="Uses Analyzer Finance x402 v2 for deterministic closed-candle data.",
    tools=get_crewai_tools(),
)
```
