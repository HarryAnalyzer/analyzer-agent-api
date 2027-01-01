"""Run a permissionless inline-rule backtest ($0.02/day) and shared TP/SL optimization ($0.20/day).

Requirements:
    pip install eth-account

Usage:
    export EVM_PRIVATE_KEY=0x...         # Wallet with >= $0.25 stablecoin (or BASE_PRIVATE_KEY)
    export X402_NETWORK=eip155:8453      # Optional: eip155:8453, eip155:56, eip155:42161, eip155:137, eip155:43114, eip155:4663, eip155:5042, eip155:196
    export X402_ASSET=0x...              # Optional token address for multi-asset chains (e.g. BSC or X Layer)
    python examples/backtest_and_optimize_x402.py
"""
import base64
import json
import os
import time
from datetime import UTC, datetime, timedelta

from signal_x402 import DEFAULT_NETWORK, request_json, select_evm_option, sign_evm_payment


def pay_x402(path: str, body: dict, private_key: str, network: str, asset: str = "", extra_headers: dict | None = None) -> dict:
    status, headers, resp = request_json("POST", path, body, extra_headers)
    if status != 402:
        raise SystemExit(f"{path}: expected 402, got {status}: {resp}")
    pr = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    challenge = json.loads(base64.b64decode(pr))
    accepted = select_evm_option(challenge, network, asset)
    x402_payload = {
        "x402Version": 2,
        "resource": challenge["resource"],
        "accepted": accepted,
        "payload": sign_evm_payment(private_key, accepted),
    }
    if challenge.get("extensions"):
        x402_payload["extensions"] = challenge["extensions"]
    encoded = base64.b64encode(json.dumps(x402_payload, separators=(",", ":")).encode()).decode()
    status2, _, paid = request_json("POST", path, body, {**(extra_headers or {}), "PAYMENT-SIGNATURE": encoded})
    if status2 not in (200, 202):
        raise SystemExit(f"{path} payment failed ({status2}): {paid}")
    return paid


def poll_result(order_id: str, order_token: str) -> dict:
    hdrs = {"X-Order-Token": order_token}
    while True:
        status, _, info = request_json("GET", f"/orders/{order_id}", headers=hdrs)
        if status != 200:
            raise SystemExit(f"Status error ({status}): {info}")
        prog = info.get("progress") or {}
        print(
            f"order={order_id[:8]} state={info['state']} "
            f"phase={prog.get('phase')} pos={prog.get('queue_position')} "
            f"trials={prog.get('completed_trials', 0)}/{prog.get('total_trials', '?')} "
            f"({prog.get('percent', 0)}%)"
        )
        if info["state"] == "DELIVERED":
            _, _, res = request_json("GET", f"/orders/{order_id}/result", headers=hdrs)
            return res
        if info["state"] in ("DELIVERY_FAILED", "FAILED_CONFIRMED", "CANCELLED", "EXPIRED"):
            raise SystemExit(f"Order ended in {info['state']}: {info.get('reason')}")
        time.sleep(max(3, int(info.get("retry_after_seconds", 5))))


def main():
    private_key = (os.environ.get("EVM_PRIVATE_KEY") or os.environ.get("BASE_PRIVATE_KEY") or "").strip()
    if not private_key:
        raise SystemExit("Set EVM_PRIVATE_KEY (or BASE_PRIVATE_KEY) with >= $0.25 USDC.")
    target_network = os.environ.get("X402_NETWORK", DEFAULT_NETWORK).strip() or DEFAULT_NETWORK
    target_asset = os.environ.get("X402_ASSET", "").strip()

    end_dt = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
    start_dt = end_dt - timedelta(days=1)

    inline_run = {
        "strategy_plan": {
            "direction": "LONG",
            "entry_conditions_long": {"ast_type": "pattern", "pattern_name": "RSI Oversold"},
            "risk_plan": {
                "stop_loss": {"type": "fixed_pct", "value": 1.5},
                "take_profit": {"type": "fixed_pct", "value": 3.0},
                "leverage": 5.0,
            },
        },
        "exchange_id": "binance_futures",
        "symbol_id": "BTC/USDT",
        "timeframe": "15m",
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
        "params": {"execution.tpsl_source": "fixed_form", "risk_plan.leverage": 5.0},
    }

    # 1. Free candle & strategy validation
    bt_input = {"product": "backtest", "run": inline_run}
    st_pre, _, pre = request_json("POST", "/strategy-preflight", {"product_input": bt_input})
    print("Free preflight:", st_pre, "usd:", pre.get("usd"), "bars:", pre.get("coverage", {}).get("bars"))

    # 2. Paid 1-step backtest ($0.02 for 1 day)
    bt_order = pay_x402("/x402/backtest", bt_input, private_key, target_network, target_asset)
    print("Backtest submitted:", bt_order["order_id"], "network:", bt_order.get("network"), "tx:", bt_order.get("settlement_tx"))
    bt_result = poll_result(bt_order["order_id"], bt_order["order_token"])
    print("Backtest metrics:", json.dumps(bt_result["trials"][0]["metrics"], indent=2))

    # 3. Paid 1-step shared TP/SL optimization ($0.20 for 1 day, 4 combos)
    opt_input = {
        "product": "optimization",
        "backtest_order_id": bt_order["order_id"],
        "run": inline_run,
        "objective": "TOTAL_RETURN",
        "constraints": {},
        "param_ranges": [
            {"param_path": "risk_plan.stop_loss.value", "values": [1.0, 2.0]},
            {"param_path": "risk_plan.take_profit.value", "values": [2.0, 3.0]},
        ],
    }
    opt_order = pay_x402(
        "/x402/optimization",
        opt_input,
        private_key,
        target_network,
        target_asset,
        extra_headers={"X-Order-Token": bt_order["order_token"]},
    )
    print("Optimization submitted:", opt_order["order_id"], "tx:", opt_order.get("settlement_tx"))
    opt_result = poll_result(opt_order["order_id"], opt_order["order_token"])
    print("Best parameters:", opt_result.get("best_parameters"))


if __name__ == "__main__":
    main()
