/**
 * ElizaOS plugin for Analyzer Finance Agent API (x402 v2).
 *
 * Exposes 4 actions:
 *   - ANALYZER_FREE_CATALOG     (free live closed-candle inventory & prices)
 *   - ANALYZER_BUY_SIGNAL       ($0.02/event closed-candle signal or boolean market scan)
 *   - ANALYZER_BUY_BACKTEST     ($0.02/day inline strategy backtest, preflight-checked)
 *   - ANALYZER_BUY_OPTIMIZATION ($0.20/day shared TP/SL grid sweep, 2-250 combos, preflight-checked)
 *
 * Required peer packages:
 *   npm install @x402/fetch @x402/evm viem
 *
 * Environment / runtime settings:
 *   EVM_PRIVATE_KEY        - Buyer wallet private key holding stablecoins on a supported chain
 *   ANALYZER_MAX_ORDER_USD - Hard per-order spending ceiling in USD (default: "2.00")
 */
import { wrapFetchWithPayment, x402Client } from "@x402/fetch";
import { registerExactEvmScheme } from "@x402/evm/exact/client";
import { privateKeyToAccount } from "viem/accounts";

const BASE_URL = "https://analyzer.finance/api/v1/agent-sales";
const DEFAULT_MAX_ORDER_USD = 2.0;

export interface ElizaRuntimeLike {
  getSetting?: (key: string) => string | undefined;
}

export interface ElizaMemoryLike {
  content?: {
    text?: string;
    data?: Record<string, unknown>;
  };
}

export interface ElizaActionResult {
  text: string;
  data?: unknown;
}

export interface ElizaActionLike {
  name: string;
  similes: string[];
  description: string;
  validate: (runtime: ElizaRuntimeLike) => Promise<boolean>;
  handler: (
    runtime: ElizaRuntimeLike,
    message: ElizaMemoryLike,
    _state?: unknown,
    options?: Record<string, unknown>,
  ) => Promise<ElizaActionResult>;
}

function getSetting(runtime: ElizaRuntimeLike, key: string): string {
  const fromRuntime = runtime.getSetting?.(key);
  if (typeof fromRuntime === "string" && fromRuntime.trim()) return fromRuntime.trim();
  const fromEnv = process.env[key];
  return typeof fromEnv === "string" ? fromEnv.trim() : "";
}

function getMaxOrderUsd(runtime: ElizaRuntimeLike): number {
  const raw = getSetting(runtime, "ANALYZER_MAX_ORDER_USD");
  const parsed = raw ? Number(raw) : DEFAULT_MAX_ORDER_USD;
  if (!Number.isFinite(parsed) || parsed <= 0) return DEFAULT_MAX_ORDER_USD;
  return parsed;
}

function buildPaidFetch(runtime: ElizaRuntimeLike): typeof fetch {
  const key = (getSetting(runtime, "EVM_PRIVATE_KEY") || getSetting(runtime, "BASE_PRIVATE_KEY")) as
    | `0x${string}`
    | "";
  if (!key) {
    throw new Error("Missing EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) in runtime settings or environment.");
  }
  const account = privateKeyToAccount(key);
  const client = new x402Client();
  // Automatically supports Base, BSC (Permit2/EIP-3009), Arbitrum, Polygon, Avalanche, Robinhood Chain (USDG), Arc (plain USDC), and X Layer (USDG/USDT0/USDC)
  registerExactEvmScheme(client, { signer: account });
  return wrapFetchWithPayment(fetch, client);
}

async function preflightStrategy(productInput: Record<string, unknown>): Promise<{ usd: number; raw: Record<string, unknown> }> {
  const res = await fetch(`${BASE_URL}/strategy-preflight`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_input: productInput }),
  });
  const body = (await res.json()) as Record<string, unknown>;
  if (!res.ok) {
    throw new Error(`Strategy preflight failed (HTTP ${res.status}): ${JSON.stringify(body)}`);
  }
  const usd = Number(body.usd ?? NaN);
  if (!Number.isFinite(usd) || usd < 0) {
    throw new Error(`Strategy preflight returned invalid price: ${JSON.stringify(body)}`);
  }
  return { usd, raw: body };
}

function extractPayload(message: ElizaMemoryLike, options?: Record<string, unknown>): Record<string, unknown> {
  if (options && typeof options === "object" && Object.keys(options).length > 0) return options;
  if (message.content?.data && typeof message.content.data === "object") return message.content.data;
  return {};
}

export const analyzerFreeCatalogAction: ElizaActionLike = {
  name: "ANALYZER_FREE_CATALOG",
  similes: ["ANALYZER_CATALOG", "CHECK_SIGNAL_PRICES", "LIST_CRYPTO_SIGNALS"],
  description:
    "Fetch Analyzer Finance's free live closed-candle signal inventory, active payment chains, and exact USD prices.",
  validate: async () => true,
  handler: async () => {
    const res = await fetch(`${BASE_URL}/catalog`);
    const catalog = (await res.json()) as Record<string, unknown>;
    if (!res.ok) {
      throw new Error(`Catalog request failed (HTTP ${res.status}): ${JSON.stringify(catalog)}`);
    }
    const inventory = Array.isArray(catalog.inventory) ? catalog.inventory : [];
    const activeNetworks = Array.isArray(catalog.active_networks) ? catalog.active_networks : [];
    return {
      text: `Analyzer Finance catalog ready: ${inventory.length} live closed-candle signals, ${activeNetworks.length} active networks, prices=${JSON.stringify(catalog.prices)}.`,
      data: catalog,
    };
  },
};

export const analyzerBuySignalAction: ElizaActionLike = {
  name: "ANALYZER_BUY_SIGNAL",
  similes: ["BUY_CRYPTO_SIGNAL", "SCAN_BINANCE_FUTURES", "GET_CLOSED_CANDLE_SIGNAL"],
  description:
    "Buy a latest closed-candle Binance USDT-M futures technical pattern signal ($0.02 USD via x402 v2). Supports symbol, pattern_id, or uppercase boolean pattern_expression (AND/OR/()/NOT). Never pass max_age_seconds.",
  validate: async (runtime) =>
    Boolean(getSetting(runtime, "EVM_PRIVATE_KEY") || getSetting(runtime, "BASE_PRIVATE_KEY")),
  handler: async (runtime, message, _state, options) => {
    const maxUsd = getMaxOrderUsd(runtime);
    if (0.02 > maxUsd) {
      throw new Error(`Refusing $0.02 signal purchase: exceeds ANALYZER_MAX_ORDER_USD ($${maxUsd.toFixed(2)}).`);
    }
    const input = extractPayload(message, options);
    const payload: Record<string, unknown> = {
      product: "signal",
      market: String(input.market ?? "binance_futures"),
      timeframe: String(input.timeframe ?? "15m"),
    };
    if (input.symbol) payload.symbol = String(input.symbol);
    if (input.pattern_id) payload.pattern_id = String(input.pattern_id);
    if (input.pattern_expression) payload.pattern_expression = String(input.pattern_expression);
    if (!payload.symbol && !payload.pattern_id && !payload.pattern_expression) {
      payload.symbol = "BTC/USDT";
    }

    const paidFetch = buildPaidFetch(runtime);
    const res = await paidFetch(`${BASE_URL}/x402/signal`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const body = (await res.json()) as Record<string, unknown>;
    if (!res.ok) {
      throw new Error(`Signal purchase failed (HTTP ${res.status}): ${JSON.stringify(body)}`);
    }
    return {
      text: `Delivered closed-candle signal (${String(payload.timeframe)}) order=${String(body.order_id ?? "")}.`,
      data: body,
    };
  },
};

export const analyzerBuyBacktestAction: ElizaActionLike = {
  name: "ANALYZER_BUY_BACKTEST",
  similes: ["RUN_STRATEGY_BACKTEST", "BACKTEST_CRYPTO_STRATEGY"],
  description:
    "Preflight and buy a deterministic inline-rule Binance USDT-M futures backtest ($0.02/day, 1d to 2y) via x402 v2. Enforces ANALYZER_MAX_ORDER_USD before paying.",
  validate: async (runtime) =>
    Boolean(getSetting(runtime, "EVM_PRIVATE_KEY") || getSetting(runtime, "BASE_PRIVATE_KEY")),
  handler: async (runtime, message, _state, options) => {
    const input = extractPayload(message, options);
    if (!input.run || typeof input.run !== "object") {
      throw new Error("Provide a complete 'run' object containing inline strategy_plan, symbol_id, timeframe, start_ts, end_ts, and exec_profile.");
    }
    const productInput: Record<string, unknown> = { product: "backtest", ...input };
    const { usd, raw: preflight } = await preflightStrategy(productInput);
    const maxUsd = getMaxOrderUsd(runtime);
    if (usd > maxUsd) {
      return {
        text: `Backtest preflight OK, but quoted price $${usd.toFixed(2)} exceeds ANALYZER_MAX_ORDER_USD ($${maxUsd.toFixed(2)}). Refusing to pay.`,
        data: { refused: true, preflight },
      };
    }

    const paidFetch = buildPaidFetch(runtime);
    const res = await paidFetch(`${BASE_URL}/x402/backtest`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(productInput),
    });
    const body = (await res.json()) as Record<string, unknown>;
    if (!res.ok) {
      throw new Error(`Backtest order failed (HTTP ${res.status}): ${JSON.stringify(body)}`);
    }
    return {
      text: `Backtest accepted ($${usd.toFixed(2)}): order_id=${String(body.order_id ?? "")}. Poll GET ${BASE_URL}/orders/${String(body.order_id ?? "")} with X-Order-Token.`,
      data: body,
    };
  },
};

export const analyzerBuyOptimizationAction: ElizaActionLike = {
  name: "ANALYZER_BUY_OPTIMIZATION",
  similes: ["OPTIMIZE_TPSL_GRID", "RUN_STRATEGY_OPTIMIZATION"],
  description:
    "Preflight and buy a flat-rate shared TP/SL parameter grid optimization ($0.20/day, 2-250 combos, equal long/short TP/SL) via x402 v2. Enforces ANALYZER_MAX_ORDER_USD before paying.",
  validate: async (runtime) =>
    Boolean(getSetting(runtime, "EVM_PRIVATE_KEY") || getSetting(runtime, "BASE_PRIVATE_KEY")),
  handler: async (runtime, message, _state, options) => {
    const input = extractPayload(message, options);
    if (!input.run || !Array.isArray(input.param_ranges)) {
      throw new Error("Provide 'run' and 'param_ranges' (2-250 shared TP/SL/limit-offset combinations).");
    }
    const productInput: Record<string, unknown> = { product: "optimization", ...input };
    const { usd, raw: preflight } = await preflightStrategy(productInput);
    const maxUsd = getMaxOrderUsd(runtime);
    if (usd > maxUsd) {
      return {
        text: `Optimization preflight OK, but quoted price $${usd.toFixed(2)} exceeds ANALYZER_MAX_ORDER_USD ($${maxUsd.toFixed(2)}). Refusing to pay.`,
        data: { refused: true, preflight },
      };
    }

    const extraHeaders: Record<string, string> = { "Content-Type": "application/json" };
    if (typeof input.source_order_token === "string" && input.source_order_token.trim()) {
      extraHeaders["X-Order-Token"] = input.source_order_token.trim();
      delete productInput.source_order_token;
    }

    const paidFetch = buildPaidFetch(runtime);
    const res = await paidFetch(`${BASE_URL}/x402/optimization`, {
      method: "POST",
      headers: extraHeaders,
      body: JSON.stringify(productInput),
    });
    const body = (await res.json()) as Record<string, unknown>;
    if (!res.ok) {
      throw new Error(`Optimization order failed (HTTP ${res.status}): ${JSON.stringify(body)}`);
    }
    return {
      text: `Optimization accepted ($${usd.toFixed(2)}): order_id=${String(body.order_id ?? "")}. Poll GET ${BASE_URL}/orders/${String(body.order_id ?? "")} with X-Order-Token.`,
      data: body,
    };
  },
};

export const analyzerFinancePlugin = {
  name: "analyzer-finance-x402",
  description:
    "Permissionless x402 v2 crypto trading signals, deterministic backtests, and 250-combo shared TP/SL optimization across 9 mainnet chains (14 payment options).",
  actions: [
    analyzerFreeCatalogAction,
    analyzerBuySignalAction,
    analyzerBuyBacktestAction,
    analyzerBuyOptimizationAction,
  ],
};

export default analyzerFinancePlugin;
