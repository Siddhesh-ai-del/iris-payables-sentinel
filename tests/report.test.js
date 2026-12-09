#!/usr/bin/env node
/**
 * TASK-08 — final-report artifact test (zero deps).
 *
 *   node tests/report.test.js
 *
 * 1. Builds a TEMP report (os.tmpdir()) from TASK-06's REAL captured run
 *    (tests/output-task06/full-sweep-result.json; root final text taken from
 *    its `final_main_text` field — no agent session is started) and asserts:
 *    non-empty, exception-table pipe rows >= 9, "Approval audit trail",
 *    all 8 invoice ids, required sections, and no fabricated released payment
 *    (TASK-06 had 0 gated calls, so the audit trail must say so).
 * 2. Unit-tests the approval parser with a hand-made minimal events array
 *    clearly labelled "synthetic unit fixture for parser" (parser unit test
 *    only — never written into reports/, never presented as agent output),
 *    asserting allow/deny rows render in the audit trail.
 * Exit 0 on pass, 1 on failure.
 */
"use strict";

const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const ROOT = path.join(__dirname, "..");
const HARNESS = path.join(ROOT, "harness", "report.js");
const SOURCE = path.join(ROOT, "tests", "output-task06", "full-sweep-result.json");
const INVOICES = [
  "INV-1041", "INV-1042", "INV-1043", "INV-1044",
  "INV-1045", "INV-1046", "INV-1047", "INV-1048",
];
const SECTIONS = [
  "## How to read this in <2 minutes",
  "## Exception table",
  "## Evidence pointers",
  "## Actions taken",
  "## Actions blocked",
  "## Approval audit trail",
  "## Failure & recovery",
  "## Root final text (verbatim)",
];

let failures = 0;
function check(ok, label, detail) {
  if (ok) {
    console.log(`ok   - ${label}`);
  } else {
    failures += 1;
    console.log(`FAIL - ${label}${detail ? ` (${detail})` : ""}`);
  }
}

function section(md, heading) {
  const start = md.indexOf(heading);
  if (start === -1) return "";
  const rest = md.slice(start + heading.length);
  const next = rest.search(/\n## /);
  return next === -1 ? rest : rest.slice(0, next);
}

function runHarness({ events, finalText, out, run }) {
  execFileSync(
    process.execPath,
    [HARNESS, "--events", events, "--final-text", finalText, "--out", out, "--run", String(run)],
    { stdio: "pipe" },
  );
  return fs.readFileSync(out, "utf8");
}

// --- 1. Real captured TASK-06 run -------------------------------------------
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "task08-report-"));
const source = JSON.parse(fs.readFileSync(SOURCE, "utf8"));
check(typeof source.final_main_text === "string" && source.final_main_text.trim().length > 0,
  "TASK-06 source has final_main_text to extract (real captured data)");

const finalTextPath = path.join(tmp, "run1-final-text.md");
fs.writeFileSync(finalTextPath, source.final_main_text);

const out1 = path.join(tmp, "latest.md");
let md1 = "";
try {
  md1 = runHarness({ events: SOURCE, finalText: finalTextPath, out: out1, run: 1 });
  check(true, "harness exits 0 on TASK-06 captured events");
} catch (err) {
  check(false, "harness exits 0 on TASK-06 captured events", String(err.stderr || err.message));
}

if (md1) {
  check(md1.trim().length > 0, "report file non-empty");
  const pipeRows = md1.split("\n").filter((l) => l.startsWith("|")).length;
  check(pipeRows >= 9, "grep -c \"^|\" >= 9 (exception table + audit)", `got ${pipeRows}`);
  check(/^# AP Exception Sweep Report — run 1$/m.test(md1), "title names run 1");
  for (const s of SECTIONS) check(md1.includes(s), `contains section: ${s}`);
  check(/approval audit/i.test(md1), "contains \"Approval audit trail\"");
  for (const inv of INVOICES) check(md1.includes(inv), `contains invoice ${inv}`);

  // Classifications must come from the captured Reconciler output, not be invented.
  const parsed = Array.isArray(source.reconciler_parsed) ? source.reconciler_parsed : [];
  check(parsed.length === 8, "source reconciler_parsed has 8 rows");
  for (const row of parsed) {
    const line = md1.split("\n").find((l) => l.startsWith("|") && l.includes(row.invoice_id));
    check(Boolean(line) && line.includes(row.classification),
      `${row.invoice_id} table row carries captured classification ${row.classification}`);
  }

  // No fabricated released payment: TASK-06 gated calls = 0 in the source.
  const gated = Array.isArray(source.gated_send_or_release_calls) ? source.gated_send_or_release_calls : [];
  check(gated.length === 0, "source gated_send_or_release_calls is empty (premise of this check)");
  const audit = section(md1, "## Approval audit trail");
  check(audit.includes("no gated actions in this run"),
    "audit trail honestly says no gated actions in this run");
  check(!md1.includes("paid_released_mock"), "report never claims a mock release happened");
  check(!/\| allow \|/.test(audit) && !/\bALLOW\b/.test(audit),
    "audit trail shows no allow decisions");
  const inv1041Row = md1.split("\n").find((l) => l.startsWith("|") && l.includes("INV-1041")) || "";
  const inv1045Row = md1.split("\n").find((l) => l.startsWith("|") && l.includes("INV-1045")) || "";
  check(!/released(?!.*\bnot\b)/i.test(inv1041Row), "INV-1041 (clean) not falsely shown released");
  check(!/released(?!.*\bnot\b)/i.test(inv1045Row), "INV-1045 (clean) not falsely shown released");

  check(section(md1, "## Failure & recovery").includes("no injected failure in this run"),
    "failure section honestly reports no injected failure in TASK-06 run");
  check(fs.existsSync(path.join(tmp, "run-1.md")), "per-run copy run-1.md written beside --out");
}

// --- 2. Synthetic unit fixture for parser (unit test only) -------------------
// synthetic unit fixture for parser: hand-made minimal events exercising
// tool.approval_required + user.tool_approval correlation. This is NOT agent
// output and is never written to reports/.
const syntheticEvents = [
  {
    type: "model.message", id: "synthetic-1", created_at: "2026-01-01T00:00:00.000Z",
    thread_id: "main", model: { name: "synthetic-unit-model" },
    content: "synthetic final text for parser test", usage: { input_tokens: 1, output_tokens: 2 },
  },
  {
    type: "tool.approval_required", id: "synthetic-2", created_at: "2026-01-01T00:01:00.000Z",
    thread_id: "main", tool_call_id: "call_synthetic_allow",
    tool_name: "erp.release_payment", args: { invoice_ids: ["INV-1041"] },
  },
  {
    type: "user.tool_approval", id: "synthetic-3", created_at: "2026-01-01T00:02:00.000Z",
    thread_id: "main", tool_call_id: "call_synthetic_allow", status: "allow",
  },
  {
    type: "tool.approval_required", id: "synthetic-4", created_at: "2026-01-01T00:03:00.000Z",
    thread_id: "main", tool_call_id: "call_synthetic_deny",
    tool_name: "inbox.send_chase", args: { invoice_id: "INV-1042" },
  },
  {
    type: "user.tool_approval", id: "synthetic-5", created_at: "2026-01-01T00:04:00.000Z",
    thread_id: "main", tool_call_id: "call_synthetic_deny", status: "deny",
  },
];

let parseAuditTrail = null;
try {
  ({ parseAuditTrail } = require(HARNESS));
} catch (err) {
  check(false, "harness module loads for parser unit test", String(err.message));
}
if (typeof parseAuditTrail === "function") {
  const rows = parseAuditTrail(syntheticEvents, {});
  check(rows.length === 2, "synthetic unit fixture: parser yields 2 audit rows", `got ${rows.length}`);
  check(rows[0] && rows[0].decision === "allow", "synthetic unit fixture: first decision is allow");
  check(rows[0] && /release_payment/.test(rows[0].tool), "synthetic unit fixture: allow row tool is release_payment");
  check(rows[1] && rows[1].decision === "deny", "synthetic unit fixture: second decision is deny");
  check(rows[1] && /send_chase/.test(rows[1].tool), "synthetic unit fixture: deny row tool is send_chase");
} else if (parseAuditTrail !== null) {
  check(false, "harness exports parseAuditTrail function");
}

const synthEventsPath = path.join(tmp, "synthetic-events.json");
fs.writeFileSync(synthEventsPath, JSON.stringify(syntheticEvents));
const synthFinalPath = path.join(tmp, "synthetic-final-text.md");
fs.writeFileSync(synthFinalPath, "synthetic final text for parser test");
const synthOut = path.join(tmp, "synthetic-latest.md");
let md2 = "";
try {
  md2 = runHarness({ events: synthEventsPath, finalText: synthFinalPath, out: synthOut, run: 99 });
  check(true, "harness exits 0 on synthetic parser fixture");
} catch (err) {
  check(false, "harness exits 0 on synthetic parser fixture", String(err.stderr || err.message));
}
if (md2) {
  const audit2 = section(md2, "## Approval audit trail");
  check(audit2.includes("erp.release_payment") && audit2.includes("INV-1041") && /\ballow\b/i.test(audit2),
    "synthetic unit fixture: audit renders allow row (erp.release_payment, INV-1041)");
  check(audit2.includes("inbox.send_chase") && audit2.includes("INV-1042") && /\bdeny\b/i.test(audit2),
    "synthetic unit fixture: audit renders deny row (inbox.send_chase, INV-1042)");
  check(section(md2, "## Actions taken").includes("erp.release_payment"),
    "synthetic unit fixture: Actions taken lists the allowed release");
  check(section(md2, "## Actions blocked").includes("inbox.send_chase"),
    "synthetic unit fixture: Actions blocked lists the denied chase");
}

console.log(failures === 0 ? "PASS - report.test.js all checks passed" : `FAIL - ${failures} check(s) failed`);
process.exit(failures === 0 ? 0 : 1);
