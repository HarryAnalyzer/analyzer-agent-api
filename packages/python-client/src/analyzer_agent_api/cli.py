"""Command-line interface and zero-dependency MCP stdio bridge."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

from . import __version__
from .client import DEFAULT_BASE_URL, DEFAULT_MCP_VERSION, AnalyzerAgentClient


def _run_mcp_stdio(mcp_url: str) -> int:
    protocol_version = DEFAULT_MCP_VERSION
    session_id: str | None = None
    api_key = os.getenv("ANALYZER_API_KEY", "").strip()
    order_token = os.getenv("ANALYZER_ORDER_TOKEN", "").strip()
    credit_token = os.getenv("ANALYZER_CREDIT_TOKEN", "").strip()

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue

        is_notification = msg.get("id") is None
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "MCP-Protocol-Version": protocol_version,
            "User-Agent": f"analyzer-agent-api/{__version__}",
        }
        if session_id:
            headers["Mcp-Session-Id"] = session_id
        if api_key:
            headers["X-API-Key"] = api_key
        if order_token:
            headers["X-Order-Token"] = order_token
        if credit_token:
            headers["X-Credit-Token"] = credit_token

        req = urllib.request.Request(
            mcp_url,
            data=json.dumps(msg).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.headers.get("MCP-Protocol-Version"):
                    protocol_version = resp.headers["MCP-Protocol-Version"]
                if resp.headers.get("Mcp-Session-Id"):
                    session_id = resp.headers["Mcp-Session-Id"]
                if resp.status == 202 or is_notification:
                    continue
                body = resp.read().decode("utf-8").strip()
                if body:
                    sys.stdout.write(body + "\n")
                    sys.stdout.flush()
        except urllib.error.HTTPError as err:
            if not is_notification:
                raw_err = err.read().decode("utf-8", errors="replace").strip()
                try:
                    json.loads(raw_err)
                    sys.stdout.write(raw_err + "\n")
                except ValueError:
                    sys.stdout.write(json.dumps({
                        "jsonrpc": "2.0",
                        "id": msg.get("id"),
                        "error": {"code": -32603, "message": f"Remote MCP HTTP {err.code}"},
                    }) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            if not is_notification:
                sys.stdout.write(json.dumps({
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "error": {"code": -32603, "message": f"Remote MCP error: {exc}"},
                }) + "\n")
                sys.stdout.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="analyzer-agent-api",
        description="CLI & MCP stdio bridge for Analyzer Finance Agent API (x402 v2, MCP, A2A).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--base-url", default=os.getenv("ANALYZER_AGENT_BASE_URL", DEFAULT_BASE_URL))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog", help="Fetch live closed-candle signals and product pricing (free)")
    sub.add_parser("samples", help="List free verified historical samples")
    sub.add_parser("terms", help="Fetch commercial terms and supported chains")
    sub.add_parser("tools", help="List all 21 remote MCP tools")
    mcp_p = sub.add_parser("mcp-stdio", help="Run zero-dependency stdio-to-Streamable-HTTP MCP bridge")
    mcp_p.add_argument("--url", default=None, help="Override remote MCP URL")

    args = parser.parse_args(argv)
    client = AnalyzerAgentClient(base_url=args.base_url)

    if args.command == "catalog":
        print(json.dumps(client.catalog(), indent=2))
        return 0
    if args.command == "samples":
        print(json.dumps(client.samples(), indent=2))
        return 0
    if args.command == "terms":
        print(json.dumps(client.terms(), indent=2))
        return 0
    if args.command == "tools":
        print(json.dumps([t.get("name") for t in client.mcp_list_tools()], indent=2))
        return 0
    if args.command == "mcp-stdio":
        mcp_url = args.url or (args.base_url.rstrip("/") + "/mcp")
        return _run_mcp_stdio(mcp_url)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
