"""OpenAI Agents SDK & CrewAI tool wrappers for Analyzer Finance Agent API (x402 v2).

Install:
    pip install "analyzer-agent-api[evm]"
    # Plus whichever framework you use:
    pip install openai-agents    # for OpenAI Agents SDK
    pip install crewai           # for CrewAI

All paid functions enforce ANALYZER_MAX_ORDER_USD (default: 2.00) and run free
`/strategy-preflight` price checks before paying for backtests or optimizations.
"""

from __future__ import annotations

import json
import os
from typing import Any

from analyzer_agent_api import AnalyzerAgentClient


def _make_client() -> tuple[AnalyzerAgentClient, float]:
    max_raw = os.getenv("ANALYZER_MAX_ORDER_USD", "").strip()
    max_usd = float(max_raw) if max_raw else 2.0
    client = AnalyzerAgentClient(
        evm_private_key=(os.getenv("EVM_PRIVATE_KEY") or os.getenv("BASE_PRIVATE_KEY") or "").strip() or None,
        network=os.getenv("X402_NETWORK", "eip155:8453").strip() or "eip155:8453",
        asset=os.getenv("X402_ASSET", "").strip(),
    )
    return client, max_usd


def _refusal(label: str, usd: float, cap: float) -> str:
    return json.dumps(
        {
            "refused": True,
            "reason": f"{label} quoted ${usd:.2f}, exceeding ANALYZER_MAX_ORDER_USD (${cap:.2f}).",
            "quoted_usd": usd,
            "max_order_usd": cap,
        }
    )


def analyzer_live_catalog() -> str:
    """FREE: Return Analyzer Finance's live closed-candle inventory, active chains, and USD prices."""
    client, _ = _make_client()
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


def analyzer_validate_strategy(product_input_json: str) -> str:
    """FREE: Validate inline strategy_plan JSON, candle coverage, and exact USD quote before paying."""
    client, _ = _make_client()
    product_input: dict[str, Any] = json.loads(product_input_json)
    return json.dumps(client.strategy_preflight(product_input))


def analyzer_buy_signal(
    timeframe: str,
    symbol: str = "",
    pattern_id: str = "",
    pattern_expression: str = "",
    market: str = "binance_futures",
) -> str:
    """PAID ($0.02): Buy latest closed-candle signal(s). Supports uppercase AND/OR/()/NOT. No max_age_seconds."""
    client, cap = _make_client()
    if 0.02 > cap:
        return _refusal("signal", 0.02, cap)
    order = client.buy_signal(
        timeframe=timeframe,
        symbol=symbol or None,
        pattern_id=pattern_id or None,
        pattern_expression=pattern_expression or None,
        market=market,
    )
    return json.dumps(order)


def analyzer_buy_backtest(backtest_input_json: str, wait: bool = True) -> str:
    """PAID ($0.02/day): Preflight-checked deterministic strategy backtest (1d-2y). Respects ANALYZER_MAX_ORDER_USD."""
    client, cap = _make_client()
    backtest_input: dict[str, Any] = json.loads(backtest_input_json)
    payload = {"product": "backtest", **backtest_input}
    pre = client.strategy_preflight(payload)
    quoted = float(pre["usd"])
    if quoted > cap:
        return _refusal("backtest", quoted, cap)
    order = client.buy_backtest(backtest_input)
    if not wait:
        return json.dumps(order)
    result = client.wait_for_result(order["order_id"], order["order_token"])
    return json.dumps({"order_id": order["order_id"], "quoted_usd": quoted, "result": result})


def analyzer_buy_optimization(
    optimization_input_json: str,
    source_order_token: str = "",
    wait: bool = True,
) -> str:
    """PAID ($0.20/day): Preflight-checked 2-250 combo shared TP/SL grid sweep. Respects ANALYZER_MAX_ORDER_USD."""
    client, cap = _make_client()
    optimization_input: dict[str, Any] = json.loads(optimization_input_json)
    payload = {"product": "optimization", **optimization_input}
    token = source_order_token or None
    pre = client.strategy_preflight(payload, order_token=token)
    quoted = float(pre["usd"])
    if quoted > cap:
        return _refusal("optimization", quoted, cap)
    order = client.buy_optimization(optimization_input, source_order_token=token)
    if not wait:
        return json.dumps(order)
    result = client.wait_for_result(order["order_id"], order["order_token"])
    return json.dumps({"order_id": order["order_id"], "quoted_usd": quoted, "result": result})


def get_openai_agent_tools() -> list[Any]:
    """Return tools wrapped with OpenAI Agents SDK `@function_tool`."""
    from agents import function_tool

    return [
        function_tool(analyzer_live_catalog),
        function_tool(analyzer_validate_strategy),
        function_tool(analyzer_buy_signal),
        function_tool(analyzer_buy_backtest),
        function_tool(analyzer_buy_optimization),
    ]


def get_crewai_tools() -> list[Any]:
    """Return tools wrapped with CrewAI `@tool`."""
    from crewai.tools import tool

    return [
        tool("analyzer_live_catalog")(analyzer_live_catalog),
        tool("analyzer_validate_strategy")(analyzer_validate_strategy),
        tool("analyzer_buy_signal")(analyzer_buy_signal),
        tool("analyzer_buy_backtest")(analyzer_buy_backtest),
        tool("analyzer_buy_optimization")(analyzer_buy_optimization),
    ]
