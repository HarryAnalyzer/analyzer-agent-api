"""LangChain / LangGraph tools for Analyzer Finance Agent API (x402 v2).

Install:
    pip install "analyzer-agent-api[evm]" langchain-core pydantic

All paid tools enforce `max_order_usd` (default $2.00). Backtest and optimization
tools run free `/strategy-preflight` price checks before submitting any payment.
"""

from __future__ import annotations

import json
import os
from typing import Any

from analyzer_agent_api import AnalyzerAgentClient
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class EmptyInput(BaseModel):
    pass


class StrategyPreflightInput(BaseModel):
    product_input: dict[str, Any] = Field(
        description=(
            "Full backtest or optimization payload containing 'product' ('backtest' or 'optimization'), "
            "'run' (with inline strategy_plan, symbol_id, timeframe, start_ts, end_ts, exec_profile), "
            "and for optimization 'param_ranges' with shared TP/SL/limit-offset axes only."
        )
    )


class BuySignalInput(BaseModel):
    timeframe: str = Field(description="Closed-candle timeframe: 5m, 15m, 30m, 1h, 4h, 1d, or 1w.")
    symbol: str | None = Field(default=None, description="Single symbol e.g. 'BTC/USDT'. Omit to scan all symbols.")
    pattern_id: str | None = Field(default=None, description="Single exact pattern ID (mutually exclusive with pattern_expression).")
    pattern_expression: str | None = Field(
        default=None,
        description="Boolean pattern expression using uppercase AND, OR, NOT and parentheses.",
    )
    market: str = Field(default="binance_futures", description="Market identifier (binance_futures).")


class BuyBacktestInput(BaseModel):
    backtest_input: dict[str, Any] = Field(
        description=(
            "Backtest payload containing 'run' with inline strategy_plan, optional "
            "exec_profile.drilldown_candles (default false), and exec_profile.same_candle_tpsl_priority "
            "('STOP_LOSS_FIRST' default or 'TAKE_PROFIT_FIRST')."
        )
    )
    wait: bool = Field(default=True, description="Poll until DELIVERED and return verified metrics.")


class BuyOptimizationInput(BaseModel):
    optimization_input: dict[str, Any] = Field(
        description=(
            "Optimization payload containing 'run' (with optional exec_profile.drilldown_candles default false "
            "and exec_profile.same_candle_tpsl_priority 'STOP_LOSS_FIRST' default or 'TAKE_PROFIT_FIRST' for "
            "standalone requests), 'objective', 'constraints', and 'param_ranges' "
            "(2 to 250 shared long/short combinations at flat $0.20/day)."
        )
    )
    source_order_token: str | None = Field(
        default=None,
        description="Optional X-Order-Token if binding to a prior backtest_order_id.",
    )
    wait: bool = Field(default=True, description="Poll until DELIVERED and return ranked results.")


def get_analyzer_tools(
    *,
    evm_private_key: str | None = None,
    network: str = "eip155:8453",
    asset: str = "",
    max_order_usd: float | None = None,
    poll_timeout: float = 600.0,
) -> list[StructuredTool]:
    """Build 5 budget-guarded LangChain tools backed by AnalyzerAgentClient."""
    cap_env = os.getenv("ANALYZER_MAX_ORDER_USD", "").strip()
    cap_usd = max_order_usd if max_order_usd is not None else (float(cap_env) if cap_env else 2.0)
    client = AnalyzerAgentClient(
        evm_private_key=evm_private_key,
        network=network,
        asset=asset,
    )

    def _check_cap(usd: float, label: str) -> str | None:
        if usd > cap_usd:
            return json.dumps(
                {
                    "refused": True,
                    "reason": f"{label} quoted ${usd:.2f}, exceeding max_order_usd (${cap_usd:.2f}).",
                    "quoted_usd": usd,
                    "max_order_usd": cap_usd,
                }
            )
        return None

    def _catalog() -> str:
        data = client.catalog()
        return json.dumps(
            {
                "prices": data.get("prices"),
                "price_units": data.get("price_units"),
                "active_networks": data.get("active_networks"),
                "signal_timeframes": data.get("signal_timeframes"),
                "inventory_count": len(data.get("inventory") or []),
                "sample_signals": (data.get("inventory") or [])[:5],
            }
        )

    def _validate_strategy(product_input: dict[str, Any]) -> str:
        return json.dumps(client.strategy_preflight(product_input))

    def _buy_signal(
        timeframe: str,
        symbol: str | None = None,
        pattern_id: str | None = None,
        pattern_expression: str | None = None,
        market: str = "binance_futures",
    ) -> str:
        blocked = _check_cap(0.02, "signal")
        if blocked:
            return blocked
        order = client.buy_signal(
            timeframe=timeframe,
            symbol=symbol,
            pattern_id=pattern_id,
            pattern_expression=pattern_expression,
            market=market,
        )
        return json.dumps(order)

    def _buy_backtest(backtest_input: dict[str, Any], wait: bool = True) -> str:
        payload = {"product": "backtest", **backtest_input}
        pre = client.strategy_preflight(payload)
        quoted = float(pre["usd"])
        blocked = _check_cap(quoted, "backtest")
        if blocked:
            return blocked
        order = client.buy_backtest(backtest_input)
        if not wait:
            return json.dumps(order)
        result = client.wait_for_result(order["order_id"], order["order_token"], poll_timeout=poll_timeout)
        return json.dumps({"order_id": order["order_id"], "quoted_usd": quoted, "result": result})

    def _buy_optimization(
        optimization_input: dict[str, Any],
        source_order_token: str | None = None,
        wait: bool = True,
    ) -> str:
        payload = {"product": "optimization", **optimization_input}
        pre = client.strategy_preflight(payload, order_token=source_order_token)
        quoted = float(pre["usd"])
        blocked = _check_cap(quoted, "optimization")
        if blocked:
            return blocked
        order = client.buy_optimization(optimization_input, source_order_token=source_order_token)
        if not wait:
            return json.dumps(order)
        result = client.wait_for_result(order["order_id"], order["order_token"], poll_timeout=poll_timeout)
        return json.dumps({"order_id": order["order_id"], "quoted_usd": quoted, "result": result})

    return [
        StructuredTool.from_function(
            func=_catalog,
            name="analyzer_live_catalog",
            description="FREE: List live closed-candle Binance futures signal inventory, active payment chains, and exact prices.",
            args_schema=EmptyInput,
        ),
        StructuredTool.from_function(
            func=_validate_strategy,
            name="analyzer_validate_strategy",
            description="FREE: Validate an inline strategy_plan, finalized candle coverage, and exact USD price before paying.",
            args_schema=StrategyPreflightInput,
        ),
        StructuredTool.from_function(
            func=_buy_signal,
            name="analyzer_buy_signal",
            description="PAID ($0.02): Buy latest closed-candle signal(s) via x402 v2. Supports 5 modes and uppercase AND/OR/()/NOT.",
            args_schema=BuySignalInput,
        ),
        StructuredTool.from_function(
            func=_buy_backtest,
            name="analyzer_buy_backtest",
            description="PAID ($0.02/day): Preflight-checked deterministic strategy backtest (1d-2y). Refuses if over max_order_usd.",
            args_schema=BuyBacktestInput,
        ),
        StructuredTool.from_function(
            func=_buy_optimization,
            name="analyzer_buy_optimization",
            description="PAID ($0.20/day): Preflight-checked flat-rate 2-250 combo shared TP/SL optimization. Refuses if over max_order_usd.",
            args_schema=BuyOptimizationInput,
        ),
    ]
