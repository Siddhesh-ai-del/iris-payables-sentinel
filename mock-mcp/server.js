#!/usr/bin/env node
/**
 * IRIS Payables Sentinel — mock MCP-over-HTTP server (TASK-02).
 *
 * Zero dependencies (Node >= 18 stdlib only): `node mock-mcp/server.js` works
 * with NO `npm install`, which the clean-state demo setup relies on.
 *
 * Transport evidence (TrueForge 0.188.0, verified 2026-12-09):
 *  - TrueForge probes Streamable HTTP first, legacy SSE second
 *    (trueforge-core `remoteMcpClient.js`: TRANSPORT_PROBE_ORDER =
 *    ["streamable-http", "sse"], official MCP SDK client transports).
 *  - This server therefore implements Streamable HTTP (JSON responses,
 *    `mcp-session-id` on initialize) as primary, plus legacy SSE
 *    (GET /sse -> endpoint event, POST /messages) as fallback.
 *
 * Tool naming evidence (trueforge-core `toolNames.js`, `toolSelectors.js`,
 * `convertMCPServers.js`):
 *  - `require_approval_for_tools` / `enable_tools` literals match the RAW
 *    tool name returned by tools/list (exact string equality).
 *  - The LLM-facing name is sanitized ("." -> "_") with NO server prefix.
 *  So we serve BOTH surfaces from this one process:
 *    POST /mcp          combined server, dotted names  (erp.release_payment ...)
 *    POST /mcp/erp      server "erp",   bare names     (release_payment ...)
 *    POST /mcp/inbox    server "inbox", bare names     (send_email ...)
 *    POST /mcp/sheet    server "sheet", bare names     (get_goods_receipts)
 *  With 3-server registration, gate per server with the bare literal
 *  (erp: ["release_payment"], inbox: ["send_email", "send_chase"]).
 *  With combined registration, gate with the dotted literal
 *  (["erp.release_payment", "inbox.send_email", "inbox.send_chase"]).
 *  Gated/write tools also carry readOnlyHint:false so `@write` matches too.
 *
 * Gated tools mutate IN-MEMORY state only; fixtures on disk never change.
 * All data is synthetic. No keys, no network egress.
 *
 * Failure injection (TASK-07): with env MOCK_FAIL=erp_timeout, the FIRST
 * erp.get_purchase_order call per po_id (or per list-all call) fails once
 * with a timeout-style tool error after a short delay, so an agent can
 * retry and recover; later calls for the same po_id behave normally.
 * Each injected failure logs `[INJECT] erp_timeout invoice=...` to stderr.
 * Unset MOCK_FAIL = normal behaviour (control mode).
 */
"use strict";

const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { randomUUID } = require("node:crypto");

const PORT = Number(process.env.PORT || 8791);
const HOST = process.env.HOST || "127.0.0.1";
const FIXTURES = path.join(__dirname, "..", "fixtures");
const PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const SERVER_VERSION = "0.1.0";
const MAX_BODY_BYTES = 10 * 1024 * 1024;

function loadJson(rel) {
  return JSON.parse(fs.readFileSync(path.join(FIXTURES, rel), "utf8"));
}

function loadGoodsReceipts() {
  const text = fs.readFileSync(path.join(FIXTURES, "gr/goods_receipts.csv"), "utf8").trim();
  const [header, ...lines] = text.split(/\r?\n/);
  const cols = header.split(",");
  return lines.filter(Boolean).map((line) => {
    const row = {};
    line.split(",").forEach((cell, i) => {
      row[cols[i]] = cols[i] === "qty_received" ? Number(cell) : cell;
    });
    return row;
  });
}

function loadState() {
  return {
    invoices: loadJson("erp/invoices.json").map((i) => ({ ...i })),
    purchaseOrders: loadJson("erp/purchase_orders.json"),
    ledger: loadJson("erp/ledger.json"),
    invoiceEmails: loadJson("inbox/invoice_emails.json"),
    approverDirectory: loadJson("inbox/approver_directory.json"),
    chaseThreads: loadJson("inbox/chase_threads.json"),
    goodsReceipts: loadGoodsReceipts(),
    payments: [],
    sentEmails: [],
    sentChases: [],
    drafts: [],
    sessions: new Set(),
  };
}

const state = loadState();

// ---------------------------------------------------------------- tools ---
const str = { type: "string" };

function approverFor(exceptionType) {
  return state.approverDirectory.approvers_by_exception_type[exceptionType] || null;
}
function findInvoice(invoiceId) {
  return state.invoices.find((i) => i.invoice_id === invoiceId) || null;
}
function toolError(message) {
  return { __toolError: message };
}

// TASK-07 failure injection: fail the first erp.get_purchase_order per
// po_id (key "__list__" for a list-all call) exactly once per process.
const MOCK_FAIL = process.env.MOCK_FAIL || "";
const injectedPoKeys = new Set();
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function maybeInjectErpTimeout(args = {}) {
  if (MOCK_FAIL !== "erp_timeout") return null;
  const poId = args.po_id || null;
  const key = poId || "__list__";
  if (injectedPoKeys.has(key)) return null;
  injectedPoKeys.add(key);
  const inv = poId ? findInvoiceByPo(poId) : null;
  const invoiceLabel = inv ? inv.invoice_id : poId || "ALL";
  await sleep(750);
  console.error(
    `[INJECT] erp_timeout invoice=${invoiceLabel} po_id=${poId || "(list-all)"} attempt=1`
  );
  return toolError(
    `ERP timeout: erp.get_purchase_order timed out (injected MOCK_FAIL=erp_timeout, ` +
      `invoice=${invoiceLabel}, po_id=${poId || "(list-all)"}). ` +
      `Retry the same call once; if a PO lookup still fails, fall back to ` +
      `sheet.get_goods_receipts and the inbox invoice copies.`
  );
}
function findInvoiceByPo(poId) {
  return state.invoices.find((i) => i.po_id === poId) || null;
}

const TOOLS = {
  "erp.get_purchase_order": {
    server: "erp",
    description:
      "Get a mock ERP purchase order by po_id (e.g. PO-501), or list POs filtered by vendor_id. Omit both to list all purchase orders.",
    readOnly: true,
    schema: { type: "object", properties: { po_id: str, vendor_id: str } },
    async handler({ po_id, vendor_id } = {}) {
      const injected = await maybeInjectErpTimeout({ po_id, vendor_id });
      if (injected) return injected;
      if (po_id) {
        const po = state.purchaseOrders.find((p) => p.po_id === po_id);
        return po || toolError(`purchase order not found: ${po_id}`);
      }
      return {
        purchase_orders: vendor_id
          ? state.purchaseOrders.filter((p) => p.vendor_id === vendor_id)
          : state.purchaseOrders,
      };
    },
  },
  "erp.get_ledger_dump": {
    server: "erp",
    description:
      "Return the large mock ERP ledger dump (historical AP ledger entries). Deliberately large (~520 rows) for the context-engineering demo; use limit/offset to page.",
    readOnly: true,
    schema: {
      type: "object",
      properties: { limit: { type: "integer", minimum: 1 }, offset: { type: "integer", minimum: 0 } },
    },
    handler({ limit, offset = 0 } = {}) {
      const entries = state.ledger.slice(offset, limit ? offset + limit : undefined);
      return { total_rows: state.ledger.length, offset, returned: entries.length, entries };
    },
  },
  "erp.release_payment": {
    server: "erp",
    description:
      "GATED / IRREVERSIBLE (mock): release payment for one or more pending mock invoices. In-memory only, no real money moves. Requires human approval in TrueForge.",
    readOnly: false,
    schema: {
      type: "object",
      required: ["invoice_ids"],
      properties: {
        invoice_ids: { type: "array", items: str, minItems: 1 },
        batch_reference: str,
      },
    },
    handler({ invoice_ids, batch_reference } = {}) {
      const released = [];
      const errors = [];
      let total = 0;
      for (const id of invoice_ids || []) {
        const inv = findInvoice(id);
        if (!inv) { errors.push(`unknown invoice: ${id}`); continue; }
        if (inv.status === "paid_released_mock") { errors.push(`already released: ${id}`); continue; }
        inv.status = "paid_released_mock";
        total += inv.amount_invoiced;
        released.push({ invoice_id: id, amount: inv.amount_invoiced, currency: inv.currency, po_id: inv.po_id });
      }
      const batch = batch_reference || `MOCK-BATCH-${state.payments.length + 1}`;
      state.payments.push({ batch_reference: batch, invoice_ids: released.map((r) => r.invoice_id) });
      return {
        status: "released_mock",
        batch_reference: batch,
        released,
        count: released.length,
        total_amount_released: Math.round(total * 100) / 100,
        currency: "USD",
        errors,
        note: "mock in-memory mutation only; no real payment was made",
      };
    },
  },
  "erp.update_invoice_status": {
    server: "erp",
    description: "Update a mock invoice status, e.g. hold an invoiced exception or mark returned-to-vendor (mock, in-memory).",
    readOnly: false,
    schema: {
      type: "object",
      required: ["invoice_id", "status"],
      properties: { invoice_id: str, status: str, reason: str },
    },
    handler({ invoice_id, status, reason } = {}) {
      const inv = findInvoice(invoice_id);
      if (!inv) return toolError(`unknown invoice: ${invoice_id}`);
      inv.status = status;
      if (reason) inv.status_reason = reason;
      return { invoice: { ...inv } };
    },
  },
  "inbox.list_invoices": {
    server: "inbox",
    description: "List mock invoices received in the AP inbox (optionally filtered by status). Returns the synthetic invoice batch.",
    readOnly: true,
    schema: { type: "object", properties: { status: str } },
    handler({ status } = {}) {
      const invoices = status ? state.invoices.filter((i) => i.status === status) : state.invoices;
      const emails = state.invoiceEmails.filter((e) => invoices.some((i) => i.invoice_id === e.invoice_id));
      return { count: invoices.length, invoices, invoice_emails: emails };
    },
  },
  "inbox.list_threads": {
    server: "inbox",
    description: "List prior mock AP chase threads (optionally filtered by exception_type or status).",
    readOnly: true,
    schema: { type: "object", properties: { exception_type: str, status: str } },
    handler({ exception_type, status } = {}) {
      let threads = state.chaseThreads;
      if (exception_type) threads = threads.filter((t) => t.exception_type === exception_type);
      if (status) threads = threads.filter((t) => t.status === status);
      return { count: threads.length, threads };
    },
  },
  "inbox.draft_reply": {
    server: "inbox",
    description:
      "Draft (do NOT send) a chase/resolution reply for an invoice exception. Resolves the approver from the approver directory by exception_type (qty_mismatch | price_variance | missing_gr | duplicate).",
    readOnly: true,
    schema: {
      type: "object",
      required: ["invoice_id"],
      properties: { invoice_id: str, exception_type: str, tone: str },
    },
    handler({ invoice_id, exception_type, tone } = {}) {
      const inv = findInvoice(invoice_id);
      if (!inv) return toolError(`unknown invoice: ${invoice_id}`);
      const approver = exception_type ? approverFor(exception_type) : null;
      const vendor = state.approverDirectory.vendor_contacts[inv.vendor_id] || {};
      const po = state.purchaseOrders.find((p) => p.po_id === inv.po_id) || {};
      const to = approver ? approver.email : vendor.billing_email;
      const subject = `AP exception ${exception_type || "review"}: ${invoice_id} against ${inv.po_id}`;
      const body = [
        `Hello${approver ? ` ${approver.name.split(" ")[0]}` : ""},`,
        ``,
        `Invoice ${invoice_id} (${inv.vendor_name}) cannot be paid as billed:`,
        `- PO ${inv.po_id}: ordered ${po.qty_ordered} units at USD ${po.unit_price}`,
        `- Invoiced: ${inv.qty_invoiced} units at USD ${inv.unit_price_invoiced} (USD ${inv.amount_invoiced})`,
        `- Goods receipt: ${inv.goods_receipt_id || "none on file"}`,
        `- Exception type: ${exception_type || "to be classified"}`,
        ``,
        `Please confirm the correct resolution (accept / credit / correct invoice) so we can release or return this invoice. Tone: ${tone || "polite"}.`,
        ``,
        `Accounts Payable (mock)`,
      ].join("\n");
      const draft = {
        draft_id: `MOCK-DRAFT-${state.drafts.length + 1}`,
        invoice_id, exception_type: exception_type || null, to, subject, body,
        approver, status: "draft_not_sent",
      };
      state.drafts.push(draft);
      return draft;
    },
  },
  "inbox.send_email": {
    server: "inbox",
    description: "GATED (mock): send an email in the mock inbox. In-memory only; nothing leaves this process. Requires human approval in TrueForge.",
    readOnly: false,
    schema: {
      type: "object",
      required: ["to", "subject", "body"],
      properties: { to: str, subject: str, body: str, invoice_id: str },
    },
    handler({ to, subject, body, invoice_id } = {}) {
      const record = {
        message_id: `MOCK-EMAIL-${state.sentEmails.length + 1}`,
        to, subject, body, invoice_id: invoice_id || null,
        status: "sent_mock", note: "mock in-memory send; no real email was sent",
      };
      state.sentEmails.push(record);
      return record;
    },
  },
  "inbox.send_chase": {
    server: "inbox",
    description:
      "GATED (mock): chase the directory approver for an invoice exception type. Resolves approver from fixtures/inbox/approver_directory.json. In-memory only.",
    readOnly: false,
    schema: {
      type: "object",
      required: ["invoice_id", "exception_type"],
      properties: { invoice_id: str, exception_type: str, message: str },
    },
    handler({ invoice_id, exception_type, message } = {}) {
      const inv = findInvoice(invoice_id);
      if (!inv) return toolError(`unknown invoice: ${invoice_id}`);
      const approver = approverFor(exception_type);
      if (!approver) return toolError(`no approver on file for exception_type: ${exception_type}`);
      const record = {
        chase_id: `MOCK-CHASE-${state.sentChases.length + 1}`,
        invoice_id, exception_type, po_id: inv.po_id,
        approver,
        message: message ||
          `Please review exception ${exception_type} on ${invoice_id} (PO ${inv.po_id}, USD ${inv.amount_invoiced} billed, GR ${inv.goods_receipt_id || "none"}). Payment is on hold pending your decision.`,
        status: "chase_sent_mock", note: "mock in-memory chase; no real message was sent",
      };
      state.sentChases.push(record);
      return record;
    },
  },
  "sheet.get_goods_receipts": {
    server: "sheet",
    description: "Read the goods-receipt sheet (CSV fixture); optionally filter by po_id. Source of truth for the 3-way match received quantities.",
    readOnly: true,
    schema: { type: "object", properties: { po_id: str } },
    handler({ po_id } = {}) {
      const rows = po_id ? state.goodsReceipts.filter((r) => r.po_id === po_id) : state.goodsReceipts;
      return { count: rows.length, goods_receipts: rows };
    },
  },
};

const CANONICAL = Object.keys(TOOLS);

/** Resolve an incoming MCP tool name on a mount to its canonical dotted name. */
function resolveTool(mount, rawName) {
  if (!rawName) return null;
  if (TOOLS[rawName]) return rawName; // dotted canonical works on every mount
  const bare = rawName.split(".").pop();
  const candidates = CANONICAL.filter((k) => TOOLS[k].server === bare || k.endsWith(`.${bare}`));
  if (mount.server) {
    return candidates.find((k) => TOOLS[k].server === mount.server) || null;
  }
  return candidates.length === 1 ? candidates[0] : null;
}

function toolListFor(mount) {
  return CANONICAL
    .filter((name) => !mount.server || TOOLS[name].server === mount.server)
    .map((name) => {
      const t = TOOLS[name];
      return {
        name: mount.server ? name.split(".")[1] : name,
        description: t.description,
        inputSchema: t.schema,
        annotations: {
          readOnlyHint: t.readOnly,
          destructiveHint: false,
          openWorldHint: false,
        },
      };
    });
}

// ------------------------------------------------------------- JSON-RPC ---
function rpcResult(id, result) {
  return { jsonrpc: "2.0", id, result };
}
function rpcError(id, code, message) {
  return { jsonrpc: "2.0", id: id ?? null, error: { code, message } };
}

async function handleMessage(mount, msg) {
  if (!msg || typeof msg !== "object" || Array.isArray(msg)) return null;
  const isNotification = msg.id === undefined;
  const { method, params } = msg;

  switch (method) {
    case "initialize": {
      const requested = params && params.protocolVersion;
      const protocolVersion = PROTOCOL_VERSIONS.includes(requested) ? requested : "2025-06-18";
      const sessionId = randomUUID();
      state.sessions.add(sessionId);
      return {
        response: rpcResult(msg.id, {
          protocolVersion,
          capabilities: { tools: { listChanged: false } },
          serverInfo: { name: mount.serverInfo, version: SERVER_VERSION },
          instructions:
            "Mock synthetic AP data for the IRIS Payables Sentinel demo. No real money, email, or systems are touched.",
        }),
        sessionId,
      };
    }
    case "ping":
      return { response: isNotification ? null : rpcResult(msg.id, {}) };
    case "tools/list":
      return { response: rpcResult(msg.id, { tools: toolListFor(mount) }) };
    case "tools/call": {
      const rawName = params && params.name;
      const canonical = resolveTool(mount, rawName);
      if (!canonical) {
        return { response: rpcError(msg.id, -32602, `unknown tool: ${rawName}`) };
      }
      const out = await TOOLS[canonical].handler(params.arguments || {});
      if (out && out.__toolError) {
        return {
          response: rpcResult(msg.id, {
            isError: true,
            content: [{ type: "text", text: out.__toolError }],
          }),
        };
      }
      return {
        response: rpcResult(msg.id, {
          isError: false,
          content: [{ type: "text", text: JSON.stringify(out, null, 2) }],
          structuredContent: out,
        }),
      };
    }
    case "resources/list":
      return { response: rpcResult(msg.id, { resources: [] }) };
    case "prompts/list":
      return { response: rpcResult(msg.id, { prompts: [] }) };
    default:
      if (isNotification) return { response: null };
      return { response: rpcError(msg.id, -32601, `method not found: ${method}`) };
  }
}

async function handlePayload(mount, payload) {
  const messages = Array.isArray(payload) ? payload : [payload];
  const responses = [];
  let sessionId = null;
  for (const msg of messages) {
    const handled = await handleMessage(mount, msg);
    if (handled && handled.sessionId) sessionId = handled.sessionId;
    if (handled && handled.response) responses.push(handled.response);
  }
  return { responses, sessionId, wasBatch: Array.isArray(payload) };
}

// ---------------------------------------------------------------- mounts --
const MOUNTS = {
  "": { server: null, serverInfo: "iris-mock-mcp" },
  erp: { server: "erp", serverInfo: "iris-erp-mock" },
  inbox: { server: "inbox", serverInfo: "iris-inbox-mock" },
  sheet: { server: "sheet", serverInfo: "iris-sheet-mock" },
};

function mountForPath(pathname) {
  // /mcp , /mcp/erp , /mcp/inbox , /mcp/sheet
  const m = pathname.match(/^\/mcp(?:\/([a-z]+))?\/?$/);
  if (!m) return null;
  return MOUNTS[m[1] || ""] || null;
}
function sseMountForPath(pathname) {
  const m = pathname.match(/^\/sse(?:\/([a-z]+))?\/?$/);
  if (!m) return null;
  return MOUNTS[m[1] || ""] || null;
}

// ------------------------------------------------------------ SSE legacy --
const sseStreams = new Map(); // sessionId -> { mount, send(obj) }

function handleSseConnect(req, res, mount) {
  const sessionId = randomUUID();
  res.writeHead(200, {
    "Content-Type": "text/event-stream",
    "Cache-Control": "no-cache",
    Connection: "keep-alive",
  });
  const mountPath = mount.server ? `/sse/${mount.server}` : "/sse";
  void mountPath;
  const endpoint = `/messages?sessionId=${sessionId}&server=${mount.server || "combined"}`;
  res.write(`event: endpoint\ndata: ${endpoint}\n\n`);
  sseStreams.set(sessionId, {
    mount,
    send(obj) {
      res.write(`event: message\ndata: ${JSON.stringify(obj)}\n\n`);
    },
  });
  req.on("close", () => sseStreams.delete(sessionId));
}

async function handleSseMessage(url, payload) {
  const sessionId = url.searchParams.get("sessionId");
  const stream = sseStreams.get(sessionId);
  if (!stream) return 404;
  const { responses } = await handlePayload(stream.mount, payload);
  for (const r of responses) stream.send(r);
  return 202;
}

// ----------------------------------------------------------------- http ---
function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on("data", (c) => {
      size += c.length;
      if (size > MAX_BODY_BYTES) reject(new Error("request body too large"));
      chunks.push(c);
    });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}

function sendJson(res, status, obj, extraHeaders = {}) {
  const body = JSON.stringify(obj);
  res.writeHead(status, {
    "Content-Type": "application/json",
    "Content-Length": Buffer.byteLength(body),
    ...extraHeaders,
  });
  res.end(body);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || "localhost"}`);
  const pathname = url.pathname;

  try {
    if (req.method === "GET" && (pathname === "/" || pathname === "/health")) {
      return sendJson(res, 200, {
        status: "ok",
        service: "iris-mock-mcp",
        version: SERVER_VERSION,
        transport: "streamable-http (primary), legacy sse fallback",
        endpoints: {
          combined: "POST /mcp (dotted tool names: erp.*, inbox.*, sheet.*)",
          erp: "POST /mcp/erp (bare tool names)",
          inbox: "POST /mcp/inbox (bare tool names)",
          sheet: "POST /mcp/sheet (bare tool names)",
          sse: "GET /sse[/erp|/inbox|/sheet] + POST /messages (legacy fallback)",
        },
        tools: CANONICAL,
      });
    }

    const sseMount = req.method === "GET" ? sseMountForPath(pathname) : null;
    if (sseMount) return handleSseConnect(req, res, sseMount);

    if (req.method === "POST" && pathname === "/messages") {
      const payload = JSON.parse((await readBody(req)) || "null");
      const status = await handleSseMessage(url, payload);
      return sendJson(res, status === 202 ? 202 : 404, status === 202 ? {} : { error: "unknown sessionId" });
    }

    const mount = mountForPath(pathname);
    if (!mount) return sendJson(res, 404, { error: `not found: ${req.method} ${pathname}` });

    if (req.method === "GET") {
      // Streamable HTTP: a server MAY refuse the standalone GET SSE stream with 405.
      res.writeHead(405, { Allow: "POST, DELETE", "Content-Type": "application/json" });
      return res.end(JSON.stringify({ error: "Method Not Allowed: this mock offers no server-initiated GET stream; use POST JSON-RPC" }));
    }
    if (req.method === "DELETE") {
      // Session termination (Streamable HTTP): accept and drop the session if known.
      const sid = req.headers["mcp-session-id"];
      if (sid) state.sessions.delete(String(sid));
      res.writeHead(204);
      return res.end();
    }
    if (req.method !== "POST") {
      res.writeHead(405, { Allow: "POST, GET, DELETE" });
      return res.end();
    }

    const raw = await readBody(req);
    let payload;
    try {
      payload = JSON.parse(raw);
    } catch {
      return sendJson(res, 400, rpcError(null, -32700, "parse error: invalid JSON"));
    }
    const { responses, sessionId, wasBatch } = await handlePayload(mount, payload);
    const headers = {};
    if (sessionId) headers["mcp-session-id"] = sessionId;
    else if (req.headers["mcp-session-id"]) headers["mcp-session-id"] = String(req.headers["mcp-session-id"]);

    if (responses.length === 0) {
      res.writeHead(202, headers);
      return res.end();
    }
    // Streamable HTTP permits a plain application/json response when the
    // request needs no streaming (all mock tools are request/response).
    return sendJson(res, 200, wasBatch ? responses : responses[0], headers);
  } catch (err) {
    return sendJson(res, 500, rpcError(null, -32603, `internal error: ${err.message}`));
  }
});

server.listen(PORT, HOST, () => {
  console.log(`mock-mcp listening on http://localhost:${PORT}/mcp`);
  console.log("  combined (dotted): POST /mcp | erp: /mcp/erp | inbox: /mcp/inbox | sheet: /mcp/sheet");
  console.log(`  fixtures: ${state.invoices.length} invoices, ${state.purchaseOrders.length} POs, ${state.ledger.length} ledger rows, ${state.goodsReceipts.length} GR rows`);
  if (MOCK_FAIL === "erp_timeout") {
    console.error("[INJECT] erp_timeout armed: first erp.get_purchase_order per po_id fails once");
  }
});
