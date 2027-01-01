/**
 * Minimal standard x402 v2 client example using @x402/fetch across all 8 EVM chains
 * (Base, BNB Smart Chain, Arbitrum, Polygon, Avalanche, Robinhood Chain, Arc, X Layer) and optionally Solana via @x402/svm.
 * For Circle Gateway nanopayments on Arc (extra.name == "GatewayWalletBatched"), also register BatchEvmScheme from @circle-fin/x402-batching.
 *
 * Install:
 *   npm install @x402/fetch @x402/evm viem
 *   # Optional for Solana: npm install @x402/svm @solana/kit
 *
 * Run:
 *   EVM_PRIVATE_KEY=0x... npx tsx examples/signal_x402.ts
 */
import { wrapFetchWithPayment, x402Client } from "@x402/fetch";
import { registerExactEvmScheme } from "@x402/evm/exact/client";
import { privateKeyToAccount } from "viem/accounts";

const BASE = "https://analyzer.finance/api/v1/agent-sales";

async function main() {
  const key = (process.env.EVM_PRIVATE_KEY || process.env.BASE_PRIVATE_KEY) as `0x${string}` | undefined;
  if (!key) throw new Error("Set EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) with >= $0.02 USDC.");

  const account = privateKeyToAccount(key);
  const client = new x402Client();
  // Automatically supports Base, BSC (Permit2/EIP-3009), Arbitrum, Polygon, Avalanche, Robinhood Chain (USDG), Arc (plain USDC), and X Layer (USDG/USDT0/USDC) from accepts[]
  registerExactEvmScheme(client, { signer: account });
  const fetchWithPayment = wrapFetchWithPayment(fetch, client);

  // 1. Discover an active closed-candle signal (free)
  const catalog = await fetch(`${BASE}/catalog`).then((r) => r.json());
  const item = catalog.inventory[0];

  // 2. Pay $0.02 USDC automatically in 1 standard x402 call
  const res = await fetchWithPayment(`${BASE}/x402/signal`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      product: "signal",
      market: item.market,
      symbol: item.symbol,
      timeframe: item.timeframe,
      pattern_id: item.pattern_id,
    }),
  });

  console.log("HTTP:", res.status);
  console.log(JSON.stringify(await res.json(), null, 2));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
