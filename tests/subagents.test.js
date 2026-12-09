#!/usr/bin/env node
/**
 * TASK-05 — sub-agent output validation.
 *
 * Validates ACTUAL recorded TrueForge sub-agent output (not fixtures):
 *  - tests/output/reconciler-output.json — child thread "Reconciler" final
 *    message extracted verbatim from the "full4" probe run
 *    (session 01m9d4dakgrqyz029t59nr11dr, turn 01m9d4daknkg9t9a1e2a94kzys):
 *    root spawned Reconciler via create_sub_agent in its first message
 *    (plan text + tool call together); the child called
 *    erp.get_purchase_order / sheet.get_goods_receipts /
 *    erp.get_ledger_dump(limit 5) and returned this JSON array.
 *  - tests/output/chaser-output.json — child thread "Chaser" final message
 *    from the chaser1 probe (session 01m9d5eyccffyg856qj1rg2hfc): root
 *    spawned Chaser via create_sub_agent with the full4 exceptions;
 *    the child made NO send/release tool calls (recorded send_attempts=[]).
 *
 * Asserts (per TASK-05 verification): exception-list JSON shape +
 * coverage of all 8 invoice ids. Classification ACCURACY vs
 * fixtures/expected/exceptions.json is printed as INFO only (that is
 * TASK-06 scope; measured 4/8 on this recording — see probe logs).
 *
 * Exit 0 = shape + coverage pass. Missing/invalid recorded output fails.
 */
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const EXPECTED_IDS = [
  "INV-1041", "INV-1042", "INV-1043", "INV-1044",
  "INV-1045", "INV-1046", "INV-1047", "INV-1048",
];
const CLASSIFICATIONS = new Set([
  "clean", "qty_mismatch", "price_variance", "missing_gr", "duplicate",
]);
const RESOLUTIONS = new Set(["approve-for-payment", "hold", "return-to-vendor"]);

let failures = 0;
function check(ok, label, detail) {
  if (ok) {
    console.log(`ok   - ${label}`);
  } else {
    failures += 1;
    console.log(`FAIL - ${label}${detail ? ` (${detail})` : ""}`);
  }
}

function loadJson(rel) {
  const p = path.join(ROOT, rel);
  if (!fs.existsSync(p)) {
    check(false, `${rel} exists [recorded agent output required]`);
    return null;
  }
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch (err) {
    check(false, `${rel} parses as JSON`, err.message);
    return null;
  }
}

// --- Reconciler output ----------------------------------------------------
const rec = loadJson("tests/output/reconciler-output.json");
if (Array.isArray(rec)) {
  check(true, "reconciler-output.json is a JSON array");
  const ids = rec.map((o) => o && o.invoice_id);
  check(
    JSON.stringify([...ids].sort()) === JSON.stringify([...EXPECTED_IDS].sort()),
    "covers all 8 invoice ids",
    `got ${JSON.stringify(ids)}`,
  );
  rec.forEach((o, i) => {
    const tag = `entry[${i}] ${o && o.invoice_id}`;
    check(typeof o.po_id === "string" && o.po_id.length > 0, `${tag}: po_id present (string)`, String(o && o.po_id));
    check(CLASSIFICATIONS.has(o.classification), `${tag}: classification valid`, String(o && o.classification));
    check(
      typeof o.evidence === "object" && o.evidence !== null && !Array.isArray(o.evidence),
      `${tag}: evidence object present`,
    );
  });

  // INFO only: accuracy vs fixture ground truth (TASK-06 scope).
  const expected = loadJson("fixtures/expected/exceptions.json");
  if (Array.isArray(expected)) {
    const exp = new Map(expected.map((e) => [e.invoice_id, e.classification]));
    const correct = rec.filter((o) => exp.get(o.invoice_id) === o.classification).length;
    console.log(`INFO - classification accuracy vs fixtures/expected: ${correct}/${rec.length} (not asserted; TASK-06)`);
    for (const o of rec) {
      if (exp.get(o.invoice_id) !== o.classification) {
        console.log(`INFO -   ${o.invoice_id}: got ${o.classification}, expected ${exp.get(o.invoice_id)}`);
      }
    }
    // INFO only: garbled field values in this recording (TASK-06 quality).
    const EVIDENCE_KEYS = new Set([
      "qty_invoiced", "qty_ordered", "qty_received", "unit_price_invoiced",
      "unit_price_ordered", "goods_receipt_id", "amount_invoiced",
    ]);
    for (const o of rec) {
      if (!/^PO-\d+$/.test(o.po_id)) {
        console.log(`INFO -   ${o.invoice_id}: garbled po_id ${JSON.stringify(o.po_id)} in recorded output`);
      }
      const badKeys = Object.keys(o.evidence || {}).filter((k) => !EVIDENCE_KEYS.has(k));
      if (badKeys.length > 0) {
        console.log(`INFO -   ${o.invoice_id}: unexpected evidence keys ${JSON.stringify(badKeys)} in recorded output`);
      }
    }
  }
}

// --- Chaser output ----------------------------------------------------------
const chaser = loadJson("tests/output/chaser-output.json");
if (Array.isArray(chaser)) {
  check(true, "chaser-output.json is a JSON array");
  check(chaser.length > 0, "chaser output non-empty");
  chaser.forEach((o, i) => {
    const tag = `chaser[${i}] ${o && o.invoice_id}`;
    check(CLASSIFICATIONS.has(o.classification) && o.classification !== "clean", `${tag}: non-clean classification`, String(o && o.classification));
    check(typeof o.approver === "string" && o.approver.length > 0, `${tag}: approver named`, String(o && o.approver));
    check(RESOLUTIONS.has(o.recommended_resolution), `${tag}: recommended_resolution valid`, String(o && o.recommended_resolution));
    check("draft" in o, `${tag}: draft field present`);
  });
}

if (failures > 0) {
  console.error(`\n${failures} check(s) failed`);
  process.exit(1);
}
console.log("\nall checks passed");
