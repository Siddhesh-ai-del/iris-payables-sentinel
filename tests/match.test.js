#!/usr/bin/env node
/**
 * TASK-06 — 3-way-match classification test (zero deps).
 *
 *   node tests/match.test.js
 *     Asserts reconciler/match.js output against
 *     fixtures/expected/exceptions.json (ground truth) for all 8 invoices.
 *     Prints "8/8 classifications match expected"; exit 0 on pass.
 *
 *   node tests/match.test.js --agent-output <path-to-reconciler-json>
 *     Additionally validates a recorded Reconciler agent output (agent
 *     evidence-object shape) with match.js#validateAgentOutput: prints
 *     shape/coverage/accuracy vs ground truth. Exit 0 iff the file parses
 *     and covers all 8 invoices with valid classifications + evidence
 *     pointers (accuracy is printed, not gated here, so a live-agent
 *     accuracy regression is visible without masking shape failures).
 */
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const {
  loadFixtures,
  matchAll,
  classifyInvoice,
  validateAgentOutput,
} = require("../reconciler/match");

const ROOT = path.join(__dirname, "..");
let failures = 0;
function check(ok, label, detail) {
  if (ok) {
    console.log(`ok   - ${label}`);
  } else {
    failures += 1;
    console.log(`FAIL - ${label}${detail ? ` (${detail})` : ""}`);
  }
}

const { invoices, purchaseOrders, goodsReceipts } = loadFixtures();
const expected = JSON.parse(
  fs.readFileSync(path.join(ROOT, "fixtures/expected/exceptions.json"), "utf8"),
);
check(expected.length === 8, "ground truth has 8 invoices", `len=${expected.length}`);

// Immutability guard: snapshot inputs, compare after matching.
const snapshot = JSON.stringify({ invoices, purchaseOrders, goodsReceipts });
const results = matchAll(invoices, purchaseOrders, goodsReceipts);
check(
  JSON.stringify({ invoices, purchaseOrders, goodsReceipts }) === snapshot,
  "matchAll does not mutate fixture inputs",
);

const expectedById = new Map(expected.map((e) => [e.invoice_id, e]));
const resultById = new Map(results.map((r) => [r.invoice_id, r]));
check(results.length === 8, "produces one result per invoice (8)");

let correct = 0;
for (const exp of expected) {
  const got = resultById.get(exp.invoice_id);
  check(Boolean(got), `${exp.invoice_id}: result present`);
  if (!got) continue;
  if (got.classification === exp.classification) correct += 1;
  check(
    got.classification === exp.classification,
    `${exp.invoice_id}: classification ${got.classification} == expected ${exp.classification}`,
  );
  check(
    got.po_id === exp.evidence.po_id,
    `${exp.invoice_id}: po_id ${got.po_id} == expected ${exp.evidence.po_id}`,
  );
  check(Array.isArray(got.evidence), `${exp.invoice_id}: evidence is an array`);
  if (got.classification !== "clean") {
    check(
      got.evidence.length > 0,
      `${exp.invoice_id}: non-clean carries evidence pointers`,
    );
    for (const ev of got.evidence) {
      check(
        typeof ev.field === "string" &&
          "invoice_value" in ev &&
          "po_value" in ev,
        `${exp.invoice_id}: evidence[${ev.field}] has field/invoice_value/po_value`,
      );
    }
  } else {
    check(
      got.evidence.length === 0,
      `${exp.invoice_id}: clean produces no exception (empty evidence)`,
    );
    check(
      exp.is_exception === false,
      `${exp.invoice_id}: ground truth agrees clean is not an exception`,
    );
  }
}
console.log(`${correct}/8 classifications match expected`);
check(correct === 8, "8/8 classifications match expected", `${correct}/8`);

// AC-specific assertions.
check(
  resultById.get("INV-1044").classification === "missing_gr" &&
    resultById.get("INV-1048").classification === "missing_gr",
  "missing-GR detected (INV-1044 and INV-1048, PO-504 has no GR row)",
);
check(
  resultById
    .get("INV-1047")
    .evidence.some((e) => e.field === "duplicate_of" && e.po_value === "INV-1041"),
  "duplicate detected (INV-1047 duplicate_of INV-1041)",
);
check(
  results.filter((r) => r.classification === "clean").length === 2 &&
    resultById.get("INV-1041").classification === "clean" &&
    resultById.get("INV-1045").classification === "clean",
  "clean invoices (INV-1041, INV-1045) produce no exception",
);
// Evidence values, spot-checked against ground truth numbers.
const evOf = (id, field) =>
  resultById
    .get(id)
    .evidence.find((e) => e.field === field);
check(
  evOf("INV-1042", "qty_invoiced")?.po_value === 100 &&
    evOf("INV-1042", "qty_invoiced")?.invoice_value === 120,
  "INV-1042 qty evidence: invoiced 120 vs ordered 100",
);
check(
  evOf("INV-1043", "unit_price_invoiced")?.invoice_value === 32 &&
    evOf("INV-1043", "unit_price_invoiced")?.po_value === 30,
  "INV-1043 price evidence: invoiced 32 vs ordered 30",
);
check(
  evOf("INV-1046", "qty_received")?.invoice_value === 80 &&
    evOf("INV-1046", "qty_received")?.po_value === 60,
  "INV-1046 qty-vs-GR evidence: invoiced 80 vs received 60",
);

// Rule-precedence unit checks on synthetic inputs (independent of fixtures).
function synth(invoice, earlierInvoices) {
  return classifyInvoice(invoice, {
    purchaseOrders: [
      { po_id: "PO-X", qty_ordered: 10, unit_price: 5 },
      { po_id: "PO-Y", qty_ordered: 10, unit_price: 5 },
    ],
    goodsReceipts: [{ gr_id: "GR-X", po_id: "PO-X", qty_received: 10 }],
    earlierInvoices: earlierInvoices || [],
  });
}
const inv = (over) => ({
  invoice_id: "INV-T1",
  po_id: "PO-X",
  qty_invoiced: 10,
  unit_price_invoiced: 5,
  amount_invoiced: 50,
  goods_receipt_id: "GR-X",
  ...over,
});
check(
  synth(inv({ invoice_id: "INV-T2", po_id: "PO-Y", goods_receipt_id: null }), [
    inv({ invoice_id: "INV-T1b", po_id: "PO-Y", goods_receipt_id: null }),
  ]).classification === "missing_gr",
  "precedence: missing_gr beats duplicate (synthetic PO-Y, no GR)",
);
check(
  synth(inv({ invoice_id: "INV-T3" }), [inv({ invoice_id: "INV-T0" })])
    .classification === "duplicate",
  "precedence: duplicate beats qty/price checks (identical earlier invoice)",
);
check(
  synth(inv({ qty_invoiced: 9, amount_invoiced: 45 })).classification ===
    "qty_mismatch",
  "qty_mismatch when invoiced qty differs from ordered/received",
);
check(
  synth(inv({ unit_price_invoiced: 6, amount_invoiced: 60 })).classification ===
    "price_variance",
  "price_variance when only price differs",
);
check(
  synth(inv({})).classification === "clean",
  "clean when invoice == PO == GR",
);

// Validator: accepts this module's own output shape and the agent shape.
const selfValidate = validateAgentOutput(results, expected);
check(
  selfValidate.valid && selfValidate.correct === 8,
  "validateAgentOutput accepts match.js output (8/8, valid)",
  selfValidate.errors.join("; "),
);
const agentShaped = results.map((r) => ({
  invoice_id: r.invoice_id,
  po_id: r.po_id,
  classification: r.classification,
  evidence: { qty_invoiced: 0 }, // agent shape: evidence object
}));
const agentValidate = validateAgentOutput(agentShaped, expected);
check(
  agentValidate.valid && agentValidate.correct === 8,
  "validateAgentOutput accepts agent evidence-object shape",
  agentValidate.errors.join("; "),
);

// Optional: validate a recorded live-agent Reconciler output file.
const argIdx = process.argv.indexOf("--agent-output");
if (argIdx >= 0) {
  const file = process.argv[argIdx + 1];
  check(Boolean(file), "--agent-output path given");
  if (file) {
    const abs = path.isAbsolute(file) ? file : path.join(ROOT, file);
    check(fs.existsSync(abs), `agent output exists: ${file}`);
    if (fs.existsSync(abs)) {
      let data = null;
      try {
        data = JSON.parse(fs.readFileSync(abs, "utf8"));
      } catch (err) {
        check(false, `agent output parses as JSON (${file})`, err.message);
      }
      if (data) {
        // Accept a bare array, or a wrapper {reconciler_output|results: [...]}.
        const rows = Array.isArray(data)
          ? data
          : data.reconciler_output || data.results;
        const v = validateAgentOutput(rows, expected);
        console.log(
          `INFO - agent output ${file}: accuracy ${v.correct}/${v.total} vs expected; shape valid=${v.valid}`,
        );
        for (const p of v.perInvoice) {
          console.log(
            `INFO -   ${p.invoice_id}: got ${p.got}, expected ${p.expected}${p.match ? "" : "  <-- MISMATCH"}`,
          );
        }
        for (const e of v.errors) console.log(`INFO -   shape: ${e}`);
        check(
          Array.isArray(rows) && v.perInvoice.length === 8,
          "agent output covers all 8 invoices with valid classifications",
          v.errors.join("; "),
        );
      }
    }
  }
}

if (failures > 0) {
  console.error(`\n${failures} check(s) failed`);
  process.exit(1);
}
console.log("\nall checks passed");
