"""Zero-dependency Python client for Analyzer Finance Streamable HTTP MCP.

Negotiates MCP protocol version (2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05)
and inspects all 21 tools including 1-step x402 purchase tools.

Usage:
    python examples/mcp_client.py
"""
import json
import urllib.request

MCP_URL = "https://analyzer.finance/api/v1/agent-sales/mcp"
PROTOCOL_VERSION = "2025-06-18"


def rpc(method: str, params: dict | None = None, req_id: int | None = 1):
    body = {"jsonrpc": "2.0", "method": method}
    if req_id is not None:
        body["id"] = req_id
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "MCP-Protocol-Version": PROTOCOL_VERSION,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode()
        return resp.status, (json.loads(raw) if raw else None)


def main():
    st, init = rpc(
        "initialize",
        {
            "protocolVersion": PROTOCOL_VERSION,
            "clientInfo": {"name": "analyzer-mcp-demo", "version": "1.1.0"},
            "capabilities": {},
        },
        req_id=1,
    )
    print("1. initialize:", st, init["result"]["protocolVersion"], init["result"]["serverInfo"])

    st_n, _ = rpc("notifications/initialized", req_id=None)
    print("2. notifications/initialized:", st_n)

    _, listed = rpc("tools/list", req_id=2)
    print("3. tools:", [t["name"] for t in listed["result"]["tools"]])

    _, offers = rpc("tools/call", {"name": "list_offers", "arguments": {}}, req_id=3)
    sc = offers["result"]["structuredContent"]
    print("4. list_offers -> ordering:", sc["ordering"], "products:", sc["products"], "prices:", sc["prices"])

    _, sample = rpc("tools/call", {"name": "get_sample", "arguments": {"sample_id": "signal-sample-1"}}, req_id=4)
    print("5. get_sample:", sample["result"]["structuredContent"]["sample_id"])


if __name__ == "__main__":
    main()
