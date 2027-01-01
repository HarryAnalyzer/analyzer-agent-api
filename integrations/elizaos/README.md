# ElizaOS Plugin (`analyzerFinancePlugin`)

Give any ElizaOS agent zero-signup access to **Analyzer Finance Agent API** via standard `x402 v2` stablecoin payments across **9 mainnet chains (14 payment options)**: Base, Solana, BNB Smart Chain (`USDT`, `USDC`, `USD1`), Arbitrum One, Polygon, Avalanche C-Chain, Robinhood Chain (`USDG`), Arc (`USDC` plain EIP-3009 or Circle Gateway `GatewayWalletBatched`), and X Layer (`USDG`, `USDT0`, `USDC`).

## Install Dependencies

```bash
npm install @x402/fetch @x402/evm viem
```

## Configure Environment

```bash
export EVM_PRIVATE_KEY=0x...         # Wallet holding USDC/USD1/USDG/USDT0 (or BSC Permit2 USDT/USDC)
export ANALYZER_MAX_ORDER_USD=2.00   # Hard per-order spending ceiling (default: 2.00)
```

## Register in Your Character / Agent Runtime

```ts
import analyzerFinancePlugin from "./integrations/elizaos/analyzerPlugin";

export const agentConfig = {
  plugins: [analyzerFinancePlugin],
};
```

## Included Actions

| Action | Cost | Safety Behavior |
|---|---|---|
| `ANALYZER_FREE_CATALOG` | Free | Reads live closed-candle inventory, active chains, and pricing |
| `ANALYZER_BUY_SIGNAL` | `$0.02 / call` | Rejects if `0.02 > ANALYZER_MAX_ORDER_USD`; supports 5 lookup modes + uppercase `AND`/`OR`/`()`/`NOT` (`matched: false` on quiet candles) |
| `ANALYZER_BUY_BACKTEST` | `$0.02 / day` | Calls free `/strategy-preflight` first; refuses to pay if quote exceeds `ANALYZER_MAX_ORDER_USD` |
| `ANALYZER_BUY_OPTIMIZATION` | `$0.20 / day` | Calls free `/strategy-preflight` first; 2–250 shared TP/SL combos; refuses to pay over cap |

## Notes

- Outputs are licensed for internal analysis only.
- Pre-payment checks fail with `409`/`422` before issuing a `402` challenge. Once settled on-chain, all sales are final (`final_sale: true`).
- For Solana SPL USDC payments, install `@x402/svm @solana/kit` and register the SVM scheme on `x402Client` alongside `registerExactEvmScheme`.
- For Circle Gateway nanopayments on Arc (`extra.name == "GatewayWalletBatched"`), register `BatchEvmScheme` from `@circle-fin/x402-batching`; plain Arc `USDC` (`extra.name == "USDC"`) works with `registerExactEvmScheme`.
- On calls with input, `PAYMENT-REQUIRED` carries the same 14 `accepts[]` options as the JSON body while `extensions.bazaar` stays in the JSON body only.
