#!/usr/bin/env node
/**
 * TASK-07 failure-injection test (zero dependencies; Node >= 18 stdlib only).
 *
 * Spawns mock-mcp/server.js twice on temp ports:
 *  - injected: PORT=8792 MOCK_FAIL=erp_timeout
 *      1st erp.get_purchase_order(PO-501) -> timeout-style tool error
 *      2nd erp.get_purchase_order(PO-501) -> success (fails ONCE per po_id)
 *      1st erp.get_purchase_order(PO-502) -> error again (once per po_id)
 *      sheet.get_goods_receipts          -> success (fallback source healthy)
 *      child stderr contains "[INJECT] erp_timeout invoice=INV-1041"
 *  - control: PORT=8793, no MOCK_FAIL
 *      1st erp.get_purchase_order(PO-501) -> success immediately
 *      child output contains no "[INJECT] ... invoice=" line
 *
 * Prints PASS/FAIL lines; exit 0 = all pass, 1 = any fail.
 * Run: node tests/failure-injection.test.js
 */
"use strict";

const { spawn } = require("node:child_process");
const path = require("node:path");

const SERVER = path.join(__dirname, "..", "mock-mcp", "server.js");
const INJECT_PORT = 8792;
const CONTROL_PORT = 8793;

let failures = 0;
function check(label, ok, detail = "") {
  if (ok) {
    console.log(`PASS ${label}${detail ? ` (${detail})` : ""}`);
  } else {
    failures += 1;
    console.log(`FAIL ${label}${detail ? ` (${detail})` : ""}`);
  }
}

function startServer(port, inject) {
  const env = { ...process.env, PORT: String(port) };
  delete env.MOCK_FAIL;
  if (inject) env.MOCK_FAIL = "erp_timeout";
  const child = spawn(process.execPath, [SERVER], {
    env,
    stdio: ["ignore", "pipe", "pipe"],
  });
  let output = "";
  child.stdout.on("data", (d) => (output += d.toString()));
  child.stderr.on("data", (d) => (output += d.toString()));
  return { child, getOutput: () => output };
}

async function waitReady(port, child, timeoutMs = 10000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (child.exitCode !== null) throw new Error(`server exited early with code ${child.exitCode}`);
    try {
      const res = await fetch(`http://127.0.0.1:${port}/health`);
      if (res.ok) return;
    } catch {
      /* not up yet */
    }
    await new Promise((r) => setTimeout(r, 150));
  }
  throw new Error(`server on port ${port} did not become ready`);
}

async function mcpCall(port, name, args) {
  const res = await fetch(`http://127.0.0.1:${port}/mcp`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name, arguments: args },
    }),
  });
  return res.json();
}

function resultText(resp) {
  const content = (resp.result && resp.result.content) || [];
  return content.map((c) => c.text || "").join("\n");
}
function isToolError(resp) {
  return Boolean(resp.result && resp.result.isError);
}

async function runInjected() {
  const { child, getOutput } = startServer(INJECT_PORT, true);
  try {
    await waitReady(INJECT_PORT, child);

    const first = await mcpCall(INJECT_PORT, "erp.get_purchase_order", { po_id: "PO-501" });
    check("injected: 1st PO-501 call errors", isToolError(first));
    check(
      "injected: 1st error is timeout-style",
      /timeout/i.test(resultText(first)),
      resultText(first).slice(0, 80)
    );

    const second = await mcpCall(INJECT_PORT, "erp.get_purchase_order", { po_id: "PO-501" });
    check(
      "injected: 2nd PO-501 call succeeds (retry recovers)",
      !isToolError(second) &&
        second.result.structuredContent &&
        second.result.structuredContent.po_id === "PO-501"
    );

    const otherPo = await mcpCall(INJECT_PORT, "erp.get_purchase_order", { po_id: "PO-502" });
    check("injected: 1st PO-502 call errors too (once per po_id)", isToolError(otherPo));

    const sheet = await mcpCall(INJECT_PORT, "sheet.get_goods_receipts", {});
    const sheetRows =
      sheet.result && sheet.result.structuredContent && sheet.result.structuredContent.goods_receipts;
    check(
      "injected: sheet.get_goods_receipts unaffected (fallback source)",
      !isToolError(sheet) && Array.isArray(sheetRows) && sheetRows.length > 0,
      `${(sheetRows || []).length} GR rows`
    );

    await new Promise((r) => setTimeout(r, 200)); // let stderr flush
    check(
      "injected: stderr logs [INJECT] line for INV-1041",
      getOutput().includes("[INJECT] erp_timeout invoice=INV-1041")
    );
  } finally {
    child.kill("SIGTERM");
  }
}

async function runControl() {
  const { child, getOutput } = startServer(CONTROL_PORT, false);
  try {
    await waitReady(CONTROL_PORT, child);

    const first = await mcpCall(CONTROL_PORT, "erp.get_purchase_order", { po_id: "PO-501" });
    check(
      "control: 1st PO-501 call succeeds immediately (no injection)",
      !isToolError(first) &&
        first.result.structuredContent &&
        first.result.structuredContent.po_id === "PO-501"
    );

    await new Promise((r) => setTimeout(r, 200));
    check(
      "control: no [INJECT] invoice line in server output",
      !/\[INJECT\][^\n]*invoice=/.test(getOutput())
    );
  } finally {
    child.kill("SIGTERM");
  }
}

(async () => {
  const watchdog = setTimeout(() => {
    console.log("FAIL watchdog: test timed out");
    process.exit(1);
  }, 60000);
  try {
    await runInjected();
    await runControl();
  } catch (err) {
    failures += 1;
    console.log(`FAIL harness error: ${err.message}`);
  } finally {
    clearTimeout(watchdog);
  }
  if (failures === 0) {
    console.log("PASS failure-injection: all checks passed");
    process.exit(0);
  }
  console.log(`FAIL failure-injection: ${failures} check(s) failed`);
  process.exit(1);
})();
