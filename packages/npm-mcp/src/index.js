export const DEFAULT_BASE_URL = "https://analyzer.finance/api/v1/agent-sales";

export class AnalyzerAgentClient {
  constructor(options = {}) {
    this.baseUrl = (options.baseUrl || DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.apiKey = options.apiKey || process.env.ANALYZER_API_KEY || "";
    this.creditToken = options.creditToken || process.env.ANALYZER_CREDIT_TOKEN || "";
    this.mcpProtocolVersion = options.mcpProtocolVersion || "2025-06-18";
  }

  _headers(extra = {}) {
    const headers = {
      Accept: "application/json",
      ...extra,
    };
    if (this.apiKey) headers["X-API-Key"] = this.apiKey;
    if (this.creditToken) headers["X-Credit-Token"] = this.creditToken;
    return headers;
  }

  async _request(method, path, { body, headers } = {}) {
    const reqHeaders = this._headers(headers);
    if (body !== undefined) reqHeaders["Content-Type"] = "application/json";
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers: reqHeaders,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    const text = await res.text();
    let data = null;
    if (text) {
      try {
        data = JSON.parse(text);
      } catch {
        data = text;
      }
    }
    return { status: res.status, headers: res.headers, data };
  }

  async catalog() {
    const { status, data } = await this._request("GET", "/catalog");
    if (status !== 200) throw new Error(`Catalog failed (${status})`);
    return data;
  }

  async terms() {
    const { status, data } = await this._request("GET", "/terms");
    if (status !== 200) throw new Error(`Terms failed (${status})`);
    return data;
  }

  async samples() {
    const { status, data } = await this._request("GET", "/samples");
    if (status !== 200) throw new Error(`Samples failed (${status})`);
    return data;
  }

  async getSample(sampleId) {
    const { status, data } = await this._request("GET", `/samples/${encodeURIComponent(sampleId)}`);
    if (status !== 200) throw new Error(`Sample ${sampleId} failed (${status})`);
    return data;
  }

  async creditBalance() {
    const { status, data } = await this._request("GET", "/credits/balance");
    if (status !== 200) throw new Error(`Credit balance failed (${status})`);
    return data;
  }

  async preflight(productInput) {
    return this._request("POST", "/preflight", { body: { product_input: productInput } });
  }

  async strategyPreflight(productInput, orderToken) {
    const headers = orderToken ? { "X-Order-Token": orderToken } : {};
    return this._request("POST", "/strategy-preflight", {
      body: { product_input: productInput },
      headers,
    });
  }

  async mcpCall(method, params = {}, id = 1) {
    return this._request("POST", "/mcp", {
      body: { jsonrpc: "2.0", id, method, params },
      headers: { "MCP-Protocol-Version": this.mcpProtocolVersion },
    });
  }

  async a2aSend(dataOrText, { version = "1.0", id = 1 } = {}) {
    const isV1 = version === "1.0";
    const part =
      typeof dataOrText === "string"
        ? isV1
          ? { text: dataOrText }
          : { kind: "text", text: dataOrText }
        : isV1
          ? { data: dataOrText }
          : { kind: "data", data: dataOrText };
    return this._request("POST", "/a2a", {
      body: {
        jsonrpc: "2.0",
        id,
        method: isV1 ? "SendMessage" : "message/send",
        params: {
          message: {
            messageId: `msg-${Date.now()}`,
            role: isV1 ? "ROLE_USER" : "user",
            parts: [part],
          },
        },
      },
      headers: isV1 ? { "A2A-Version": "1.0" } : {},
    });
  }
}

export default AnalyzerAgentClient;
