---
id: TASK-06
title: 3-way match + exception classification logic
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-05]
---

# TASK-06 — three-way-match-logic

## Description
Core matching job of the AP agent: each invoice ↔ PO ↔ GR, classified as qty mismatch / price variance / missing GR / duplicate / clean, driven by fixtures with machine-checkable expected answers. Runs inside the Reconciler sub-agent context (capability 02).

## Requirements
- Matching logic compares invoice line qty/price vs `fixtures/erp/purchase_orders.json` and receipt qty in `fixtures/gr/goods_receipts.csv`.
- Classification output must agree with `fixtures/expected/exceptions.json` for every invoice (from TASK-02).
- Classification executes in Reconciler's context; root receives only the structured exception list.
- Evidence pointer per exception (invoice id, PO id, differing field, both values).
- User (guide) involvement: none required for implementation; user spot-checks one classified exception at the M2 review.

## Expected output
`reconciler/match.js` (or equivalent logic in the sub-agent prompt + harness), `tests/match.test.js`; fixture changes only if a real mismatch is found (then update expected file with a note).

## Acceptance criteria
- [x] Test run classifies all 8 invoices correctly vs expected-answer file — `node tests/match.test.js` exit 0, prints `8/8 classifications match expected` (2026-12-09)
- [x] Each non-clean exception carries evidence pointers (invoice id, PO id, differing fields) — `evidence: [{field, invoice_value, po_value}]` per differing field, asserted for all 6 non-clean
- [x] Missing-GR case detected (invoice with no receipt row) — INV-1044 + INV-1048 (PO-504), `qty_received`/`goods_receipt_id` evidence null
- [x] Duplicate case detected (same invoice/PO pair twice) — INV-1047 `duplicate_of` INV-1041 (same PO/qty/price/amount/GR)
- [x] Clean invoices produce no exception — INV-1041 + INV-1045: `clean`, empty evidence array

## Verification method
(to-be-run checks)
```
node tests/match.test.js   # exit 0; prints "8/8 classifications match expected"
python3 -c "import json;e=json.load(open('fixtures/expected/exceptions.json'));assert len(e)==8"   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done — 2026-12-09. Implemented `reconciler/match.js` (deterministic, zero-dep, pure: rules in agent-instructions order missing_gr → duplicate → qty_mismatch vs ordered-or-received → price_variance → clean; evidence as differing-field pointers) + `tests/match.test.js` (exit 0, `8/8 classifications match expected`; also `--agent-output <file>` mode using exported `validateAgentOutput`). Rule order verified load-bearing vs ground truth: missing_gr beats duplicate (INV-1044/INV-1048 both PO-504, identical signature, both `missing_gr`); INV-1046 qty_mismatch via GR-received arm only. Agent-instructions comparison: `agent/iris-payables-sentinel.json` step 3(c) rules are identical in order/semantics to match.js (evidence shape differs: object vs pointer array — validator accepts both); no rule mismatch to report, agent/ untouched. Live evidence (AC "executes in Reconciler's context"): ONE full sweep on `iris-payables-sentinel` (cloud nemotron) session `01m9dbz5nvanteb1hvwy757v1d`, 186.4s, state done — plan+Reconciler spawn in first message, Reconciler child JSON 8/8 vs ground truth, Chaser 6 drafts (hold), 0 gated send/release calls, 0 approval pauses, mock still 8 pending. Artifacts: `tests/output-task06/{live-evidence.md, reconciler-child-output.json, chaser-child-output.json, full-sweep-transcript.log, full-sweep-result.json}`.
