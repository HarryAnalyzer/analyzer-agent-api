# `analyzer-agent-mcp`

Zero-dependency **MCP stdio bridge** and **JavaScript client** for the [Analyzer Finance Agent API](https://analyzer.finance/agents/).

Connect Claude Desktop, Cursor, Windsurf, Cline, or any custom AI agent to **21 live MCP tools** for Binance USDT-M futures Market Technical & Verdict Snapshots (`$0.02/call`), Cross-Venue Derivatives & Funding Arb across 9 venues (`$0.02/call`), Token Security Audits (`$0.02/call`), a Polymarket & Kalshi scanner (`$0.02/call`), closed-candle technical pattern signals (`$0.02/event`), deterministic historical strategy backtests (`$0.02/day`, `$7.30`/1y with 4-field shorthand), and shared TP/SL parameter grid optimizations (`$0.20/day`, `$73.00`/1y, 2–250 combos) — settled permissionlessly via **x402 v2** across **7 mainnet chains (9 stablecoin rails)**:

- **Base** (`USDC`), **Solana** (`SPL USDC`), **BNB Smart Chain** (`USDT`, `USDC`, `USD1`), **Arbitrum One** (`USDC`), **Polygon** (`Native USDC`), **Avalanche C-Chain** (`USDC`), and **Robinhood Chain** (`USDG`).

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

## Programmatic Usage (Node.js 18+)

```js
import { AnalyzerAgentClient } from "analyzer-agent-mcp";

const client = new AnalyzerAgentClient();
const catalog = await client.catalog();
console.log("Live signals:", catalog.inventory.length, "Prices:", catalog.prices);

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
