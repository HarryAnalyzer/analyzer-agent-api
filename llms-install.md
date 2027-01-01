# Installing Analyzer Finance Agent API MCP Server in Cline

This guide tells Cline (and other MCP clients) how to install and verify the **Analyzer Finance Agent API** MCP server (`v1.6.0`, 56 tools) in one step with no signup, no account, and no API key required.

## Option 1 (Recommended): Direct Streamable HTTP MCP

Add the following entry to your Cline `cline_mcp_settings.json` file under `mcpServers`:

```json
{
  "mcpServers": {
    "analyzer-agent-sales": {
      "url": "https://analyzer.finance/api/v1/agent-sales/mcp",
      "type": "streamableHttp",
      "disabled": false,
      "autoApprove": [
        "list_offers",
        "list_products",
        "get_terms",
        "get_sample",
        "validate_input",
        "validate_strategy",
        "position_size",
        "get_swap_status",
        "get_perp_account"
      ]
    }
  }
}
```

- **No authentication is required** to connect, list all 56 tools, inspect live prices/samples, validate strategies, calculate position sizes, quote swaps, or build free unsigned perp orders (Hyperliquid and Pacifica on Solana).
- Paid tools (`buy_*`, `buy_alert_plan`, `purchase`) return a standard HTTP `402 PAYMENT-REQUIRED` challenge when called without a payment signature or prepaid credit token, so they never spend funds unexpectedly.
- Optional prepaid credit header (if the user already bought a credit pack at `https://analyzer.finance/agents/products/credits/`):

```json
{
  "mcpServers": {
    "analyzer-agent-sales": {
      "url": "https://analyzer.finance/api/v1/agent-sales/mcp",
      "type": "streamableHttp",
      "headers": {
        "X-Credit-Token": "act_YOUR_PREPAID_CREDIT_TOKEN"
      },
      "disabled": false
    }
  }
}
```

## Option 2: Local Stdio MCP Bridge (`npx`)

If the user prefers a local stdio transport (Node.js 18+ required, zero external dependencies):

```json
{
  "mcpServers": {
    "analyzer-agent-sales": {
      "command": "npx",
      "args": ["-y", "analyzer-agent-mcp"],
      "env": {
        "ANALYZER_CREDIT_TOKEN": ""
      },
      "disabled": false
    }
  }
}
```

Leave `ANALYZER_CREDIT_TOKEN` empty (or omit `env`) for free discovery, validation, samples, position sizing, swap quotes, and free unsigned perp order builders (Hyperliquid and Pacifica on Solana).

## Verify Installation (Free, Zero Cost)

After adding the server to `cline_mcp_settings.json`:

1. Confirm Cline connects and discovers **56 tools** from `analyzer-agent-sales`.
2. Call the free tool `list_offers` with empty arguments `{}` (or `list_products` with `{}`).
3. Confirm it returns live product prices, active payment networks (9 mainnet chains), and free sample IDs (`signal-sample-1`, `backtest-sample-1`, `optimization-sample-1`).

## Troubleshooting

- **Paid tool returns `402 PAYMENT-REQUIRED`:** Expected when no `payment_signature` or `X-Credit-Token` is supplied; nothing was charged. Tell the user the exact USD price shown in the challenge before authorizing payment.
- **Node.js unavailable for Option 2:** Switch to Option 1 (direct Streamable HTTP) — it requires no local runtime or packages.
- **Documentation & Free Samples:** https://analyzer.finance/agents/docs/
