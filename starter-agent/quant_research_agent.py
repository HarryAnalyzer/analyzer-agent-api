"""Autonomous Quant Research Starter Agent for Analyzer Finance Agent API (x402 v2).

Zero signup. Zero API key. Built-in budget ceiling (--max-usd) and free preflight checks.

Install:
    pip install "analyzer-agent-api[evm]"       # pay on an EVM network (EVM_PRIVATE_KEY)
    pip install "analyzer-agent-api[solana]"    # pay on Solana with SPL USDC (SOLANA_PRIVATE_KEY, no SOL needed)

Examples:
    # 1. Free dry-run ($0.00): live catalog + boolean strategy preflight + exact USD quotes
    python starter-agent/quant_research_agent.py --mode dry-run --symbol BTC/USDT --timeframe 15m --days 30

    # 2. Live closed-candle market-wide boolean signal scan ($0.02)
    EVM_PRIVATE_KEY=0x... python starter-agent/quant_research_agent.py --mode signal --timeframe 15m --expression "RSI Oversold AND Bullish Engulfing"

    # 3. Autonomous Backtest -> conditional Shared TP/SL Grid Optimization
    EVM_PRIVATE_KEY=0x... python starter-agent/quant_research_agent.py --mode research --symbol BTC/USDT --timeframe 15m --days 30 --optimize --max-usd 7.00

    # 4. The same signal purchase paid on Solana (SPL USDC; the facilitator pays the network fee)
    SOLANA_PRIVATE_KEY=<base58 keypair> python starter-agent/quant_research_agent.py --mode signal --network solana --timeframe 15m --expression "RSI Oversold AND Bullish Engulfing"
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime, timedelta
from typing import Any

from analyzer_agent_api import AnalyzerAgentClient


def build_inline_run(
    *,
    symbol: str,
    timeframe: str,
    days: int,
    expression: str,
    stop_loss_pct: float = 1.5,
    take_profit_pct: float = 3.0,
    leverage: float = 5.0,
) -> dict[str, Any]:
    end_dt = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
    start_dt = end_dt - timedelta(days=max(1, min(730, days)))
    return {
        "strategy_plan": {
            "direction": "LONG",
            "entry_conditions_long": {
                "ast_type": "pattern_expression",
                "expression": expression,
            },
            "risk_plan": {
                "stop_loss": {"type": "fixed_pct", "value": stop_loss_pct},
                "take_profit": {"type": "fixed_pct", "value": take_profit_pct},
                "leverage": leverage,
            },
        },
        "exchange_id": "binance_futures",
        "symbol_id": symbol,
        "timeframe": timeframe,
        "start_ts": start_dt.isoformat(),
        "end_ts": end_dt.isoformat(),
        "initial_capital": 10000.0,
        "trend_filter_enabled": False,
        "exec_profile": {
            "entry_mode": "AUTO",
            "long_enabled": True,
            "short_enabled": False,
            "fill_rule": "INTRABAR_OHLC",
            "fee_pct": 0.04,
            "fee_min_per_order": 0.0,
            "slippage_bps": 0.0,
            "slippage_mode": "FIXED",
            "cooldown_candle": False,
            "drilldown_candles": False,
            "same_candle_tpsl_priority": "STOP_LOSS_FIRST",
        },
        "params": {
            "execution.tpsl_source": "fixed_form",
            "risk_plan.leverage": leverage,
        },
    }


def extract_metrics(result: dict[str, Any]) -> dict[str, Any]:
    trials = result.get("trials") or []
    if not trials:
        return {}
    metrics = trials[0].get("metrics") or {}
    return {
        "total_trades": metrics.get("total_trades"),
        "win_rate": metrics.get("win_rate"),
        "profit_factor": metrics.get("profit_factor"),
        "total_return_pct": metrics.get("total_return_pct"),
        "max_drawdown_pct": metrics.get("max_drawdown_pct"),
        "sharpe_ratio": metrics.get("sharpe_ratio"),
        "sortino_ratio": metrics.get("sortino_ratio"),
    }


def run_dry_run(client: AnalyzerAgentClient, args: argparse.Namespace) -> dict[str, Any]:
    catalog = client.catalog()
    run_cfg = build_inline_run(
        symbol=args.symbol,
        timeframe=args.timeframe,
        days=args.days,
        expression=args.strategy_expression,
    )
    bt_input = {"product": "backtest", "run": run_cfg}
    bt_pre = client.strategy_preflight(bt_input)

    opt_input = {
        "product": "optimization",
        "run": run_cfg,
        "objective": "SHARPE",
        "constraints": {"min_trades": 5},
        "param_ranges": [
            {"param_path": "risk_plan.stop_loss.value", "values": [1.0, 1.5, 2.0]},
            {"param_path": "risk_plan.take_profit.value", "values": [2.0, 3.0, 4.0]},
        ],
    }
    opt_pre = client.strategy_preflight(opt_input)
    return {
        "mode": "dry-run",
        "spent_usd": 0.0,
        "live_inventory_count": len(catalog.get("inventory") or []),
        "active_networks": [n.get("network") for n in (catalog.get("active_networks") or [])],
        "prices": catalog.get("prices"),
        "backtest_preflight": {
            "usd": bt_pre.get("usd"),
            "quantity": bt_pre.get("quantity"),
            "unit": bt_pre.get("unit"),
            "bars": (bt_pre.get("coverage") or {}).get("bars"),
        },
        "optimization_preflight": {
            "usd": opt_pre.get("usd"),
            "quantity": opt_pre.get("quantity"),
            "unit": opt_pre.get("unit"),
            "combinations": 9,
        },
    }


def run_signal(client: AnalyzerAgentClient, args: argparse.Namespace) -> dict[str, Any]:
    if args.pattern_id and args.expression:
        raise SystemExit("--pattern-id and --expression are mutually exclusive.")
    if 0.02 > args.max_usd:
        raise SystemExit(f"Refusing $0.02 signal purchase: exceeds --max-usd (${args.max_usd:.2f}).")
    order = client.buy_signal(
        timeframe=args.timeframe,
        symbol=args.symbol or None if (args.pattern_id or args.expression) else (args.symbol or "BTC/USDT"),
        pattern_id=args.pattern_id or None,
        pattern_expression=args.expression or None,
        market="binance_futures",
    )
    payment = client.last_payment or {}
    return {
        "mode": "signal",
        "order_id": order.get("order_id"),
        "order_token": order.get("order_token"),
        "network": order.get("network") or payment.get("network"),
        "settlement_tx": order.get("settlement_tx") or payment.get("transaction"),
        "signal": order.get("signal"),
    }


def run_research(client: AnalyzerAgentClient, args: argparse.Namespace) -> dict[str, Any]:
    run_cfg = build_inline_run(
        symbol=args.symbol,
        timeframe=args.timeframe,
        days=args.days,
        expression=args.strategy_expression,
    )
    bt_input = {"product": "backtest", "run": run_cfg}
    bt_pre = client.strategy_preflight(bt_input)
    bt_usd = float(bt_pre["usd"])
    if bt_usd > args.max_usd:
        return {
            "mode": "research",
            "refused": True,
            "reason": f"Backtest quote ${bt_usd:.2f} exceeds --max-usd (${args.max_usd:.2f}).",
            "backtest_usd": bt_usd,
        }

    bt_order = client.buy_backtest({"run": run_cfg})
    bt_result = client.wait_for_result(bt_order["order_id"], bt_order["order_token"])
    metrics = extract_metrics(bt_result)
    summary: dict[str, Any] = {
        "mode": "research",
        "spent_usd": bt_usd,
        "backtest_order_id": bt_order["order_id"],
        "backtest_tx": bt_order.get("settlement_tx"),
        "backtest_metrics": metrics,
        "optimization": None,
    }

    if not args.optimize:
        return summary

    pf = float(metrics.get("profit_factor") or 0.0)
    dd = float(metrics.get("max_drawdown_pct") or 100.0)
    if pf < args.min_pf or dd > args.max_dd:
        summary["optimization"] = {
            "skipped": True,
            "reason": f"Backtest gate not met (PF={pf:.2f} < {args.min_pf:.2f} or DD={dd:.2f}% > {args.max_dd:.2f}%).",
        }
        return summary

    opt_payload: dict[str, Any] = {
        "backtest_order_id": bt_order["order_id"],
        "run": run_cfg,
        "objective": args.objective,
        "constraints": {"min_trades": args.min_trades},
        "param_ranges": [
            {"param_path": "risk_plan.stop_loss.value", "values": [1.0, 1.5, 2.0, 2.5]},
            {"param_path": "risk_plan.take_profit.value", "values": [2.0, 3.0, 4.0, 6.0]},
        ],
    }
    opt_pre = client.strategy_preflight(
        {"product": "optimization", **opt_payload},
        order_token=bt_order["order_token"],
    )
    opt_usd = float(opt_pre["usd"])
    if bt_usd + opt_usd > args.max_usd:
        summary["optimization"] = {
            "skipped": True,
            "reason": f"Combined cost ${bt_usd + opt_usd:.2f} exceeds --max-usd (${args.max_usd:.2f}).",
            "optimization_usd": opt_usd,
        }
        return summary

    opt_order = client.buy_optimization(opt_payload, source_order_token=bt_order["order_token"])
    opt_result = client.wait_for_result(opt_order["order_id"], opt_order["order_token"])
    summary["spent_usd"] = round(bt_usd + opt_usd, 4)
    summary["optimization"] = {
        "order_id": opt_order["order_id"],
        "tx": opt_order.get("settlement_tx"),
        "combinations": 16,
        "best_parameters": opt_result.get("best_parameters"),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyzer Finance Autonomous Quant Research Starter Agent")
    parser.add_argument("--mode", choices=["dry-run", "signal", "research"], default="dry-run")
    parser.add_argument(
        "--network",
        default=os.getenv("X402_NETWORK", "eip155:8453"),
        help="Payment network: an EVM id such as eip155:8453 (EVM_PRIVATE_KEY), or solana (SOLANA_PRIVATE_KEY).",
    )
    parser.add_argument("--asset", default=os.getenv("X402_ASSET", ""))
    parser.add_argument("--timeframe", default="15m", choices=["5m", "15m", "30m", "1h", "4h", "1d", "1w"])
    parser.add_argument("--symbol", default="BTC/USDT", help="Symbol e.g. BTC/USDT. Pass '' with --expression for market-wide scan.")
    parser.add_argument("--pattern-id", default="")
    parser.add_argument("--expression", default="", help="Signal boolean expression (uppercase AND/OR/NOT).")
    parser.add_argument(
        "--strategy-expression",
        default="RSI Oversold AND NOT RSI Overbought",
        help="Inline strategy_plan boolean entry expression (uppercase AND/OR/NOT).",
    )
    parser.add_argument("--days", type=int, default=30, help="Backtest/optimization window (1 to 730 UTC days).")
    parser.add_argument("--max-usd", type=float, default=1.00, help="Hard USD budget cap for this run.")
    parser.add_argument("--optimize", action="store_true", help="Follow passing backtest with shared TP/SL grid sweep.")
    parser.add_argument("--objective", default="SHARPE", choices=["NET_PROFIT", "TOTAL_RETURN", "WIN_RATE", "PROFIT_FACTOR", "SHARPE", "MIN_DRAWDOWN", "BALANCED"])
    parser.add_argument("--min-pf", type=float, default=1.0, help="Minimum profit factor gate before optimizing.")
    parser.add_argument("--max-dd", type=float, default=25.0, help="Maximum drawdown %% gate before optimizing.")
    parser.add_argument("--min-trades", type=int, default=5, help="Minimum trades constraint for optimization.")
    args = parser.parse_args()

    client = AnalyzerAgentClient(network=args.network, asset=args.asset)
    if args.mode == "dry-run":
        output = run_dry_run(client, args)
    elif args.mode == "signal":
        output = run_signal(client, args)
    else:
        output = run_research(client, args)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
