# Roadmap — `analyzer-agent-api`

This repository hosts **MIT-licensed open-source client tooling** for the [Analyzer Finance Agent API](https://analyzer.finance/agents/).

## Open-Source Scope vs. Hosted Compute Scope

- **Open-Source Public Goods (MIT, in this repo):**
  - Multi-network `x402 v2` signing starters (EIP-3009, canonical Permit2, Solana SPL `TransferChecked`)
  - Zero-dependency npm MCP stdio bridge (`analyzer-agent-mcp`) and Python client/CLI (`analyzer-agent-api`)
  - Agent framework integrations (`Claude`/`Cursor`/`Claude Code`, `ElizaOS`, `LangChain`, `OpenAI Agents SDK`, `CrewAI`)
  - Autonomous quant research starter agent (`starter-agent/quant_research_agent.py`)
  - Mirrored discovery manifests (`x402`, `A2A`, `MCP`, `ERC-8004`)
- **Hosted Compute Infrastructure (self-funded, usage-priced on `analyzer.finance`):**
  - 600+ pattern closed-candle detection engine on finalized Binance USDT-M futures data
  - Distributed historical backtesting (`$0.02/day`) and flat-rate 250-combo shared TP/SL optimization (`$0.20/day`)

## Shipped

- [x] Standard 1-step `x402 v2` support across **9 mainnet chains / 14 payment options** (Base, Solana, BSC `USDT`/`USDC`/`USD1`, Arbitrum, Polygon, Avalanche, Robinhood Chain `USDG`, Arc `USDC` and Circle Gateway, X Layer `USDG`/`USDT0`/`USDC`)
- [x] Official MCP Registry (`io.github.HarryAnalyzer/analyzer-agent-api`, 56 tools) + `npm` (`analyzer-agent-mcp`) + `PyPI` (`analyzer-agent-api`)
- [x] Dual-version A2A (`v1.0` & `v0.3`) + ERC-8004 on-chain identities across all 8 EVM chains
- [x] AI framework integrations (`Claude`/`Cursor`, `ElizaOS`, `LangChain`, `OpenAI Agents SDK`, `CrewAI`)
- [x] Autonomous quant research starter agent with dry-run & hard budget caps (`starter-agent/quant_research_agent.py`)
- [x] Dedicated multi-chain starter covering all 8 EVM chains / 12 plain EVM rails (`examples/multichain_x402.py`)
- [x] Circle's Arc (`eip155:5042`): gasless EIP-3009 USDC and Circle Gateway nanopayments (`examples/arc_x402.py`)
- [x] OKX X Layer (`eip155:196`): gasless EIP-3009 `USDG`, `USDT0`, and `USDC`

## Planned Open-Source Milestones

- [ ] **Solana Open-Source Agent Toolkit Adapter:** Self-contained MIT module for sponsored SPL `TransferChecked` (`20_000` CUs) + MCP/A2A tool wiring
- [ ] **Public Backtest & Optimization Sample Fixtures:** SHA-256 verified JSON fixtures for offline CI/schema testing by agent builders
- [ ] **Community Recipes:** Additional tutorials for automated post-candle outcome auditing and multi-timeframe risk gating
- [ ] **Batch / High-Volume Developer Helpers:** Optional helpers for teams scheduling recurring candle-close scans
