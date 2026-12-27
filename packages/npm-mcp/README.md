# `analyzer-agent-mcp`

Zero-dependency **MCP stdio bridge** and **JavaScript client** for the [Analyzer Finance Agent API](https://analyzer.finance/agents/).

Connect Claude Desktop, Cursor, Windsurf, Cline, or any custom AI agent to **56 live MCP tools** for Binance USDT-M futures Market Technical & Verdict Snapshots (`$0.05/call`), Cross-Venue Derivatives & Funding Arb across 7 venues (`$0.05/call`), Token Scam-Risk Checks (`$0.02/call`), address and x402 seller checks, funding for one coin, indicators, movers, DeFi yields, stablecoin pegs and network fees (from `$0.005/call`), alert plans, swap quotes, a Polymarket & Kalshi scanner (`$0.05/call`), closed-candle technical pattern signals (`$0.02/event`), deterministic historical strategy backtests (`$0.02/day`, `$7.30`/1y with 4-field shorthand), and shared TP/SL parameter grid optimizations (`$0.20/day`, `$73.00`/1y, 2–250 combos) — settled permissionlessly via **x402 v2** across **9 mainnet chains (14 payment options)**:

- **Base** (`USDC`), **Solana** (`SPL USDC`), **BNB Smart Chain** (`USDT`, `USDC`, `USD1`), **Arbitrum One** (`USDC`), **Polygon** (`Native USDC`), **Avalanche C-Chain** (`USDC`), **Robinhood Chain** (`USDG`), Circle's **Arc** (`USDC`, plain x402 or Circle Gateway nanopayment), and **X Layer** (`USDG`, `USDT0`, `USDC`).

No account, no API key, and no manual approval required.

## 1-Command MCP Setup (Claude Desktop / Cursor / Windsurf)

Add this to your MCP configuration (`claude_desktop_config.json` or `.cursor/mcp.json`):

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

Or connect directly via Streamable HTTP (no bridge needed):

```json
{
  "mcpServers": {
    "analyzer-finance": {
      "url": "https://analyzer.finance/api/v1/agent-sales/mcp"
    }
  }
}
```

## Pay Without a Wallet: Prepaid Credit

MCP hosts such as Claude Desktop and Cursor cannot sign an x402 payment. Buy a prepaid pack once (`$5`, `$25` or `$100`, with a 10%, 20% or 30% bonus) at `https://analyzer.finance/api/v1/agent-sales/x402/credits`, then give the bridge the returned `credit_token`. Every paid tool is charged to the balance. Needs version `1.3.0` or later.

```json
{
  "mcpServers": {
    "analyzer-finance": {
      "command": "npx",
      "args": ["-y", "analyzer-agent-mcp"],
      "env": { "ANALYZER_CREDIT_TOKEN": "act_..." }
    }
  }
}
```

With a direct Streamable HTTP connection, send the header `X-Credit-Token: act_...` instead.

## Programmatic Usage (Node.js 18+)

```js
import { AnalyzerAgentClient } from "analyzer-agent-mcp";

const client = new AnalyzerAgentClient();
const catalog = await client.catalog();
console.log("Signal preview rows:", catalog.inventory.length, "Prices:", catalog.prices, "Credit packs:", catalog.credits.packs);

const samples = await client.samples();
console.log("Free verified samples:", samples.samples.map((s) => s.sample_id));
```

## Links

- **Docs & Interactive Workbench:** https://analyzer.finance/agents/
- **OpenAPI 3.1 (`x-payment-info`):** https://analyzer.finance/api/v1/agent-sales/openapi.json
- **A2A Agent Card:** https://analyzer.finance/.well-known/agent-card.json
- **GitHub Repository:** https://github.com/HarryAnalyzer/analyzer-agent-api

## License

MIT
