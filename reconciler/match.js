#!/usr/bin/env node
/**
 * TASK-06 — deterministic 3-way match (invoice <-> PO <-> goods receipt).
 *
 * Pure, zero-dependency, never mutates its inputs. Classifies every invoice
 * as exactly one of: clean | qty_mismatch | price_variance | missing_gr |
 * duplicate, using the same rule order encoded in the Reconciler sub-agent
 * instructions (agent/iris-payables-sentinel.json step 3c):
 *
 *   1. no GR row for po_id                                   -> missing_gr
 *   2. else same po/qty/price/amount/GR as an earlier invoice -> duplicate
 *   3. else qty_invoiced != PO.qty_ordered
 *           or qty_invoiced != GR.qty_received               -> qty_mismatch
 *   4. else unit_price_invoiced != PO.unit_price             -> price_variance
 *   5. else                                                  -> clean
 *
 * Rule order is load-bearing and verified against
 * fixtures/expected/exceptions.json:
 *  - INV-1044 and INV-1048 share PO-504 with identical qty/price/amount/GR
 *    (null). Duplicate-first would misclassify INV-1048 as duplicate;
 *    ground truth is missing_gr for both, so missing_gr must win.
 *  - INV-1046 matches PO qty (80 == 80) but GR received only 60, so the
 *    "or != qty_received" arm is required for qty_mismatch.
 *  - INV-1047 duplicates INV-1041 exactly (PO-501, 100, 12.0, 1200, GR-9001).
 *
 * Output per invoice:
 *   { invoice_id, po_id, classification,
 *     evidence: [{ field, invoice_value, po_value }] }
 * evidence lists only the differing field(s) (po_value = PO/GR-side value);
 * clean invoices carry an empty evidence array (no exception).
 *
 * Usage:  node reconciler/match.js [fixturesDir]   # prints JSON array
 */
"use strict";

const fs = require("node:fs");
const path = require("node:path");

const CLASSIFICATIONS = new Set([
  "clean",
  "qty_mismatch",
  "price_variance",
  "missing_gr",
  "duplicate",
]);

const EPS = 1e-9;
function numEq(a, b) {
  if (typeof a !== "number" || typeof b !== "number") return a === b;
  return Math.abs(a - b) <= EPS;
}
function sameValue(a, b) {
  if (typeof a === "number" && typeof b === "number") return numEq(a, b);
  return a === b; // covers string / null goods_receipt_id
}

/** Minimal CSV parser (handles quoted fields; fixtures need no more). */
function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = "";
  let inQuotes = false;
  const pushField = () => {
    row.push(field);
    field = "";
  };
  const pushRow = () => {
    pushField();
    rows.push(row);
    row = [];
  };
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (inQuotes) {
      if (ch === '"') {
        if (text[i + 1] === '"') {
          field += '"';
          i += 1;
        } else {
          inQuotes = false;
        }
      } else {
        field += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ",") {
      pushField();
    } else if (ch === "\n") {
      pushRow();
    } else if (ch !== "\r") {
      field += ch;
    }
  }
  if (field.length > 0 || row.length > 0) pushRow();
  const [header, ...data] = rows.filter((r) => r.some((c) => c !== ""));
  return data.map((r) =>
    Object.fromEntries(header.map((h, i) => [h, r[i] !== undefined ? r[i] : ""])),
  );
}

/** Parse goods_receipts.csv rows, coercing qty_received to a number. */
function parseGoodsReceipts(csvText) {
  return parseCsv(csvText).map((r) => ({
    ...r,
    qty_received: r.qty_received === "" ? null : Number(r.qty_received),
  }));
}

/** Load the three fixture sources (read-only). Default: ../fixtures. */
function loadFixtures(fixturesDir) {
  const base = fixturesDir
    ? path.resolve(fixturesDir)
    : path.join(__dirname, "..", "fixtures");
  const invoices = JSON.parse(
    fs.readFileSync(path.join(base, "erp", "invoices.json"), "utf8"),
  );
  const purchaseOrders = JSON.parse(
    fs.readFileSync(path.join(base, "erp", "purchase_orders.json"), "utf8"),
  );
  const goodsReceipts = parseGoodsReceipts(
    fs.readFileSync(path.join(base, "gr", "goods_receipts.csv"), "utf8"),
  );
  return { invoices, purchaseOrders, goodsReceipts };
}

function duplicateOf(invoice, earlierInvoices) {
  return (
    earlierInvoices.find(
      (e) =>
        e.po_id === invoice.po_id &&
        sameValue(e.qty_invoiced, invoice.qty_invoiced) &&
        sameValue(e.unit_price_invoiced, invoice.unit_price_invoiced) &&
        sameValue(e.amount_invoiced, invoice.amount_invoiced) &&
        sameValue(e.goods_receipt_id ?? null, invoice.goods_receipt_id ?? null),
    ) || null
  );
}

/**
 * Classify one invoice. `context` = { purchaseOrders, goodsReceipts,
 * earlierInvoices } (all earlier invoices in input order, for duplicates).
 * Returns a fresh result object; inputs are never mutated.
 */
function classifyInvoice(invoice, context) {
  const { purchaseOrders = [], goodsReceipts = [], earlierInvoices = [] } =
    context || {};
  const po = purchaseOrders.find((p) => p.po_id === invoice.po_id) || null;
  const gr = goodsReceipts.find((g) => g.po_id === invoice.po_id) || null;
  const base = { invoice_id: invoice.invoice_id, po_id: invoice.po_id };

  // 1. Missing GR (wins over duplicate: INV-1044 / INV-1048).
  if (!gr) {
    return {
      ...base,
      classification: "missing_gr",
      evidence: [
        {
          field: "goods_receipt_id",
          invoice_value: invoice.goods_receipt_id ?? null,
          po_value: null,
        },
        {
          field: "qty_received",
          invoice_value: invoice.qty_invoiced,
          po_value: null,
        },
      ],
    };
  }

  // 2. Duplicate of an earlier invoice (same PO/qty/price/amount/GR).
  const earlier = duplicateOf(invoice, earlierInvoices);
  if (earlier) {
    return {
      ...base,
      classification: "duplicate",
      evidence: [
        {
          field: "duplicate_of",
          invoice_value: invoice.invoice_id,
          po_value: earlier.invoice_id,
        },
        { field: "po_id", invoice_value: invoice.po_id, po_value: earlier.po_id },
        {
          field: "qty_invoiced",
          invoice_value: invoice.qty_invoiced,
          po_value: earlier.qty_invoiced,
        },
        {
          field: "unit_price_invoiced",
          invoice_value: invoice.unit_price_invoiced,
          po_value: earlier.unit_price_invoiced,
        },
        {
          field: "amount_invoiced",
          invoice_value: invoice.amount_invoiced,
          po_value: earlier.amount_invoiced,
        },
        {
          field: "goods_receipt_id",
          invoice_value: invoice.goods_receipt_id ?? null,
          po_value: earlier.goods_receipt_id ?? null,
        },
      ],
    };
  }

  // 3. Quantity mismatch vs PO ordered or vs GR received.
  const qtyEvidence = [];
  if (!po || !numEq(invoice.qty_invoiced, po.qty_ordered)) {
    qtyEvidence.push({
      field: "qty_invoiced",
      invoice_value: invoice.qty_invoiced,
      po_value: po ? po.qty_ordered : null,
    });
  }
  if (!numEq(invoice.qty_invoiced, gr.qty_received)) {
    qtyEvidence.push({
      field: "qty_received",
      invoice_value: invoice.qty_invoiced,
      po_value: gr.qty_received,
    });
  }
  if (qtyEvidence.length > 0) {
    return { ...base, classification: "qty_mismatch", evidence: qtyEvidence };
  }

  // 4. Price variance vs PO unit price.
  if (!po || !numEq(invoice.unit_price_invoiced, po.unit_price)) {
    return {
      ...base,
      classification: "price_variance",
      evidence: [
        {
          field: "unit_price_invoiced",
          invoice_value: invoice.unit_price_invoiced,
          po_value: po ? po.unit_price : null,
        },
      ],
    };
  }

  // 5. Clean: no exception, no evidence pointers.
  return { ...base, classification: "clean", evidence: [] };
}

/** Classify every invoice, preserving input order. Pure. */
function matchAll(invoices, purchaseOrders, goodsReceipts) {
  return invoices.map((invoice, i) =>
    classifyInvoice(invoice, {
      purchaseOrders,
      goodsReceipts,
      earlierInvoices: invoices.slice(0, i),
    }),
  );
}

/**
 * Validate agent (Reconciler child) JSON output against ground truth.
 * Accepts the agent shape — evidence as an object with named keys
 * (qty_invoiced, qty_ordered, ...) — as well as this module's array shape.
 * `expected` = fixtures/expected/exceptions.json entries.
 * Returns { valid, correct, total, perInvoice, errors } without mutating
 * either input. Accuracy is reported; shape/coverage errors are listed.
 */
function validateAgentOutput(agentOutput, expected) {
  const errors = [];
  const perInvoice = [];
  let rows = agentOutput;
  if (rows && !Array.isArray(rows) && Array.isArray(rows.results)) rows = rows.results;
  if (!Array.isArray(rows)) {
    return {
      valid: false,
      correct: 0,
      total: Array.isArray(expected) ? expected.length : 0,
      perInvoice,
      errors: ["agent output is not a JSON array"],
    };
  }
  const expectedById = new Map(
    (expected || []).map((e) => [e.invoice_id, e]),
  );
  const seen = new Set();
  let correct = 0;
  for (const row of rows) {
    const id = row && row.invoice_id;
    if (typeof id !== "string" || id.length === 0) {
      errors.push(`entry without invoice_id: ${JSON.stringify(row)}`);
      continue;
    }
    seen.add(id);
    const exp = expectedById.get(id);
    if (!exp) errors.push(`${id}: not in expected ground truth`);
    if (typeof row.po_id !== "string" || row.po_id.length === 0) {
      errors.push(`${id}: po_id missing/not a string`);
    } else if (exp && row.po_id !== exp.evidence.po_id) {
      errors.push(`${id}: po_id ${row.po_id} != expected ${exp.evidence.po_id}`);
    }
    if (!CLASSIFICATIONS.has(row.classification)) {
      errors.push(`${id}: invalid classification ${JSON.stringify(row.classification)}`);
    }
    const ev = row.evidence;
    const evPresent =
      Array.isArray(ev)
        ? ev.length > 0
        : ev && typeof ev === "object" && Object.keys(ev).length > 0;
    if (row.classification !== "clean" && row.classification !== undefined && !evPresent) {
      errors.push(`${id}: non-clean classification without evidence pointers`);
    }
    const match = Boolean(exp) && row.classification === exp.classification;
    if (match) correct += 1;
    perInvoice.push({
      invoice_id: id,
      expected: exp ? exp.classification : null,
      got: row.classification ?? null,
      match,
    });
  }
  for (const exp of expected || []) {
    if (!seen.has(exp.invoice_id)) errors.push(`${exp.invoice_id}: missing from agent output`);
  }
  return {
    valid: errors.length === 0,
    correct,
    total: (expected || []).length,
    perInvoice,
    errors,
  };
}

module.exports = {
  CLASSIFICATIONS,
  parseCsv,
  parseGoodsReceipts,
  loadFixtures,
  classifyInvoice,
  matchAll,
  validateAgentOutput,
};

if (require.main === module) {
  const { invoices, purchaseOrders, goodsReceipts } = loadFixtures(process.argv[2]);
  console.log(JSON.stringify(matchAll(invoices, purchaseOrders, goodsReceipts), null, 2));
}
