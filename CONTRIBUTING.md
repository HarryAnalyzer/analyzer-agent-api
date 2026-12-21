# Contributing to `analyzer-agent-api`

Thank you for helping improve the open-source client SDKs, MCP bridge, agent integrations, and examples for the **Analyzer Finance Agent API**.

## Scope

This public MIT-licensed repository covers:
- Standalone `x402 v2` examples (EVM EIP-3009, BSC Permit2, Solana SPL `TransferChecked`)
- `packages/npm-mcp` (`analyzer-agent-mcp`) and `packages/python-client` (`analyzer-agent-api`)
- Framework integrations under `integrations/`
- Reference autonomous agents under `starter-agent/`
- Public discovery manifests under `manifests/`

The hosted pattern engine, candle storage, and compute workers run on `analyzer.finance` and are not part of this repository.

## Guidelines

1. **No secrets or credentials:** Never commit private keys, API keys, `.env` files, or funded wallet mnemonics.
2. **Dry-run by default:** Examples and framework wrappers should avoid auto-paying on import and should enforce an explicit spending ceiling (`ANALYZER_MAX_ORDER_USD` / `--max-usd`) for backtests and optimizations.
3. **Preserve exact API contracts:**
   - Do **not** include `max_age_seconds` on signal endpoints (strictly latest finalized closed candle only).
   - Keep unquoted boolean operators uppercase (`AND`, `OR`, `NOT`).
   - Keep optimization TP/SL parameters symmetric/shared (no separate long/short overrides).
   - Default `exec_profile.drilldown_candles` to `false` (opt-in `true` for finalized 1m resolution) and `exec_profile.same_candle_tpsl_priority` to `"STOP_LOSS_FIRST"` (`"TAKE_PROFIT_FIRST"` optional).
4. **Honest messaging:** Never claim guaranteed profits, win rates, or trade-execution capability. Analyzer Finance Agent API is strictly read-only, deterministic market intelligence.
5. **Small, focused pull requests:** Include a clear summary and link to any relevant issue or chain specification.

## License

By contributing, you agree that your contributions will be licensed under the repository's [MIT License](./LICENSE).
