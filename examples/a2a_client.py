"""Zero-dependency Python client for Analyzer Finance A2A (v1.0 and v0.3).

Reads the standard Agent Card at /.well-known/agent-card.json and calls free
discovery and preflight actions via POST /api/v1/agent-sales/a2a.

Usage:
    python examples/a2a_client.py
"""
import json
import urllib.request

CARD_URL = "https://analyzer.finance/.well-known/agent-card.json"


def post_jsonrpc(url: str, method: str, params: dict, *, req_id: int = 1, a2a_version: str | None = None):
    headers = {"Content-Type": "application/json"}
    if a2a_version:
        headers["A2A-Version"] = a2a_version
    body = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status, resp.headers.get("A2A-Version"), json.loads(resp.read().decode())


def main():
    with urllib.request.urlopen(CARD_URL, timeout=15) as resp:
        card = json.loads(resp.read().decode())
    endpoint = card["supportedInterfaces"][0]["url"]
    print("1. Agent Card:", card["name"], "skills:", [s["id"] for s in card["skills"]], "endpoint:", endpoint)

    # A2A v1.0 SendMessage (structured catalog request)
    st, ver, res_v1 = post_jsonrpc(
        endpoint,
        "SendMessage",
        {
            "message": {
                "messageId": "msg-catalog-1",
                "role": "ROLE_USER",
                "parts": [{"data": {"action": "catalog"}}],
            }
        },
        req_id=1,
        a2a_version="1.0",
    )
    task_v1 = res_v1["result"]["task"]
    catalog = task_v1["artifacts"][0]["parts"][0]["data"]
    print("2. A2A v1.0 SendMessage:", st, f"A2A-Version={ver}", task_v1["status"]["state"], "prices:", catalog["prices"])

    # A2A v1.0 free pricing preflight
    _, _, pre_res = post_jsonrpc(
        endpoint,
        "SendMessage",
        {
            "message": {
                "messageId": "msg-preflight-2",
                "role": "ROLE_USER",
                "parts": [
                    {
                        "data": {
                            "action": "preflight",
                            "product": "signal",
                            "market": "binance_futures",
                            "symbol": "BTC/USDT",
                            "timeframe": "5m",
                            "pattern_id": "RSI Oversold",
                        }
                    }
                ],
            }
        },
        req_id=2,
        a2a_version="1.0",
    )
    pre_task = pre_res["result"]["task"]
    pre_data = pre_task["artifacts"][0]["parts"][0]["data"]
    print("3. A2A v1.0 preflight:", pre_task["status"]["state"], f"${pre_data['price_usd']} USDC")

    # A2A v0.3 legacy message/send (terms)
    st3, ver3, res_v03 = post_jsonrpc(
        endpoint,
        "message/send",
        {
            "message": {
                "messageId": "msg-terms-3",
                "role": "user",
                "parts": [{"kind": "data", "data": {"action": "terms"}}],
            }
        },
        req_id=3,
    )
    task_v03 = res_v03["result"]
    print("4. A2A v0.3 message/send:", st3, f"A2A-Version={ver3}", task_v03["kind"], task_v03["status"]["state"])


if __name__ == "__main__":
    main()
