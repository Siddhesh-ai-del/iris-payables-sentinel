#!/usr/bin/env node
/** End-to-end MCP probe: initialize -> notifications/initialized -> tools/list -> tools/call
 *  against every mount, using Streamable-HTTP semantics (Accept + mcp-session-id).
 *  Usage: node probe.js [baseUrl]   (default http://localhost:8791) */
"use strict";

const BASE = (process.argv[2] || "http://localhost:8791").replace(/\/$/, "");

async function rpc(path, body, sessionId) {
  const headers = {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
  };
  if (sessionId) headers["mcp-session-id"] = sessionId;
  const res = await fetch(`${BASE}${path}`, { method: "POST", headers, body: JSON.stringify(body) });
  const text = await res.text();
  return { status: res.status, sessionId: res.headers.get("mcp-session-id"), json: text ? JSON.parse(text) : null };
}

async function probeMount(path, expectTools) {
  const init = await rpc(path, {
    jsonrpc: "2.0", id: 1, method: "initialize",
    params: {
      protocolVersion: "2025-06-18",
      capabilities: {},
      clientInfo: { name: "iris-probe", version: "0.1.0" },
    },
  });
  if (init.status !== 200 || !init.json.result || !init.sessionId) {
    throw new Error(`${path} initialize failed: HTTP ${init.status} ${JSON.stringify(init.json)}`);
  }
  const sid = init.sessionId;
  await rpc(path, { jsonrpc: "2.0", method: "notifications/initialized" }, sid);
  const list = await rpc(path, { jsonrpc: "2.0", id: 2, method: "tools/list" }, sid);
  const names = (list.json.result.tools || []).map((t) => t.name);
  for (const want of expectTools) {
    if (!names.includes(want)) throw new Error(`${path} tools/list missing ${want}; got ${names.join(", ")}`);
  }
  console.log(`OK ${path} protocol=${init.json.result.protocolVersion} session=${sid.slice(0, 8)}… tools=[${names.join(", ")}]`);
  return sid;
}

(async () => {
  const dotted = [
    "erp.get_purchase_order", "erp.get_ledger_dump", "erp.release_payment", "erp.update_invoice_status",
    "inbox.list_invoices", "inbox.list_threads", "inbox.draft_reply", "inbox.send_email", "inbox.send_chase",
    "sheet.get_goods_receipts",
  ];
  await probeMount("/mcp", dotted);
  await probeMount("/mcp/erp", ["get_purchase_order", "get_ledger_dump", "release_payment", "update_invoice_status"]);
  await probeMount("/mcp/inbox", ["list_invoices", "list_threads", "draft_reply", "send_email", "send_chase"]);
  await probeMount("/mcp/sheet", ["get_goods_receipts"]);

  const call = await rpc("/mcp/erp", {
    jsonrpc: "2.0", id: 3, method: "tools/call",
    params: { name: "get_purchase_order", arguments: { po_id: "PO-501" } },
  });
  const po = call.json.result.structuredContent;
  if (!po || po.po_id !== "PO-501") throw new Error(`tools/call get_purchase_order failed: ${JSON.stringify(call.json)}`);
  console.log(`OK tools/call erp.get_purchase_order PO-501 -> ${po.vendor_name}, USD ${po.amount_ordered}`);
  console.log("ALL PROBES PASSED");
})().catch((e) => {
  console.error(`PROBE FAILED: ${e.message}`);
  process.exit(1);
});
