#!/usr/bin/env node
import readline from "node:readline";

const DEFAULT_MCP_URL = "https://analyzer.finance/api/v1/agent-sales/mcp";
const DEFAULT_PROTOCOL_VERSION = "2025-06-18";
const VERSION = "1.3.0";

function parseArgs(argv) {
  let url = process.env.ANALYZER_MCP_URL || DEFAULT_MCP_URL;
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") {
      process.stdout.write(
        [
          `analyzer-agent-mcp v${VERSION}`,
          "",
          "Zero-dependency stdio-to-Streamable-HTTP MCP bridge for Analyzer Finance Agent API.",
          "",
          "Usage:",
          "  npx -y analyzer-agent-mcp [--url <mcp-endpoint>]",
          "",
          "Environment variables:",
          "  ANALYZER_MCP_URL        Override remote MCP endpoint (default: https://analyzer.finance/api/v1/agent-sales/mcp)",
          "  ANALYZER_API_KEY        Optional X-API-Key header for registered saved strategies",
          "  ANALYZER_ORDER_TOKEN    Optional default X-Order-Token header",
          "  ANALYZER_CREDIT_TOKEN   Optional prepaid credit token (X-Credit-Token): paid tools are charged to the balance, no wallet needed",
          "",
          "Docs: https://analyzer.finance/agents/",
        ].join("\n") + "\n"
      );
      process.exit(0);
    }
    if (arg === "--version" || arg === "-v") {
      process.stdout.write(`${VERSION}\n`);
      process.exit(0);
    }
    if (arg === "--url" && argv[i + 1]) {
      url = argv[i + 1];
      i += 1;
    }
  }
  return { url };
}

const { url: MCP_URL } = parseArgs(process.argv.slice(2));
let negotiatedVersion = DEFAULT_PROTOCOL_VERSION;
let sessionId = null;

function writeLine(obj) {
  process.stdout.write(JSON.stringify(obj) + "\n");
}

async function forwardMessage(msg) {
  const isNotification = msg.id === undefined || msg.id === null;
  const headers = {
    "Content-Type": "application/json",
    Accept: "application/json",
    "MCP-Protocol-Version": negotiatedVersion,
    "User-Agent": `analyzer-agent-mcp/${VERSION}`,
  };
  if (sessionId) headers["Mcp-Session-Id"] = sessionId;
  if (process.env.ANALYZER_API_KEY) headers["X-API-Key"] = process.env.ANALYZER_API_KEY;
  if (process.env.ANALYZER_ORDER_TOKEN) headers["X-Order-Token"] = process.env.ANALYZER_ORDER_TOKEN;
  if (process.env.ANALYZER_CREDIT_TOKEN) headers["X-Credit-Token"] = process.env.ANALYZER_CREDIT_TOKEN;

  try {
    const res = await fetch(MCP_URL, {
      method: "POST",
      headers,
      body: JSON.stringify(msg),
    });

    const respVersion = res.headers.get("mcp-protocol-version");
    if (respVersion) negotiatedVersion = respVersion;
    const respSession = res.headers.get("mcp-session-id");
    if (respSession) sessionId = respSession;

    if (res.status === 202 || isNotification) {
      return;
    }

    const raw = await res.text();
    if (!raw.trim()) {
      return;
    }

    let parsed;
    try {
      parsed = JSON.parse(raw);
    } catch {
      writeLine({
        jsonrpc: "2.0",
        id: msg.id,
        error: {
          code: -32603,
          message: `Non-JSON response from remote MCP endpoint (HTTP ${res.status})`,
        },
      });
      return;
    }

    writeLine(parsed);
  } catch (err) {
    if (!isNotification) {
      writeLine({
        jsonrpc: "2.0",
        id: msg.id,
        error: {
          code: -32603,
          message: `Remote MCP request failed: ${err instanceof Error ? err.message : String(err)}`,
        },
      });
    }
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

let queue = Promise.resolve();

rl.on("line", (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch {
    writeLine({
      jsonrpc: "2.0",
      id: null,
      error: { code: -32700, message: "Parse error" },
    });
    return;
  }
  queue = queue.then(() => forwardMessage(msg));
});

rl.on("close", () => {
  queue.finally(() => process.exit(0));
});
