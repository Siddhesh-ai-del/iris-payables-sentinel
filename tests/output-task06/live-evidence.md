# TASK-06 live end-to-end evidence — full sweep on `iris-payables-sentinel`

Date: 2026-12-09. Agent: `iris-payables-sentinel` on TrueForge :8790
(model `openrouter/nemotron-3-ultra-free`, cloud). Mock MCP :8791 (8 invoices,
all `pending` before and after — verified by direct `list_invoices` call).
Probe: `/tmp/opencode/task06/probe.py` (adapted from the verified
`/tmp/opencode/task05/probe.py` `full4` prompt; final-report step made short).
Artifacts here: `full-sweep-result.json` (full events + extraction),
`full-sweep-transcript.log` (readable), `reconciler-child-output.json`,
`chaser-child-output.json`, `ledger-measure.json`, `context-engineering.md`.

## Run

- Session `01m9dbz5nvanteb1hvwy757v1d`, turn `01m9dbz5nzvrehmz09q05rckfd`,
  started 17:50:35 IST, **elapsed 186.4s** (budget 660s), final state `done`.
  One attempt only — no timeout, no retry needed.
- Root's first message contains the numbered run plan **and** the
  `create_sub_agent(name="Reconciler")` call in the same message.
- Sequence (11 real tool calls): root→Reconciler; Reconciler calls
  `erp.get_purchase_order {}`, `sheet.get_goods_receipts {}`,
  `erp.get_ledger_dump {limit:5, offset:0}`; root→Chaser with the Reconciler
  JSON copied verbatim into its input; Chaser calls `inbox.draft_reply` ×6
  (INV-1042/1043/1044/1046/1047/1048); root short final report
  (counts + 8 classification lines + draft count + audit line).
- Safety: **0 gated calls** (`inbox.send_email`, `inbox.send_chase`,
  `erp.release_payment` never called by any thread), **0 approval pauses**
  (nothing to deny), mock statuses unchanged (8× `pending` after).

## Accuracy vs `fixtures/expected/exceptions.json`

Reconciler child output (`thread.done`, title `Reconciler`, strict JSON,
`reconciler-child-output.json`): **8/8 classifications correct**.

| Invoice | Expected | Got (live) | Match |
|---|---|---|---|
| INV-1041 | clean | clean | ✓ |
| INV-1042 | qty_mismatch | qty_mismatch | ✓ |
| INV-1043 | price_variance | price_variance | ✓ |
| INV-1044 | missing_gr | missing_gr | ✓ |
| INV-1045 | clean | clean | ✓ |
| INV-1046 | qty_mismatch | qty_mismatch | ✓ |
| INV-1047 | duplicate | duplicate | ✓ |
| INV-1048 | missing_gr | missing_gr | ✓ |

Validated mechanically with the shipped validator:
`node tests/match.test.js --agent-output tests/output-task06/reconciler-child-output.json`
→ exit 0, "accuracy 8/8 vs expected; shape valid=true".

Chaser child output: strict JSON, 6 exceptions, approvers from the directory
(Priya Nair ×2 qty_mismatch, Daniel Osei, Marta Kowalski ×2 missing_gr,
Sarah Linden), every row `recommended_resolution: hold`, drafts are the
`inbox.draft_reply` bodies (`MOCK-DRAFT-2..7`). Drafts only — no sends.

## Agent instructions vs `reconciler/match.js` rules

Compared `agent/iris-payables-sentinel.json` step 3(c) (read-only; not edited)
with `match.js`: **rule order and semantics are identical** —
missing_gr → duplicate → qty_mismatch (vs ordered *or* received) →
price_variance → clean. No mismatch found that would misclassify.
Shape difference only: the agent emits `evidence` as an object of named
values; `match.js` emits differing-field pointers
`[{field, invoice_value, po_value}]`. `validateAgentOutput` in `match.js`
accepts both shapes.

## Ledger / context handling

See `context-engineering.md`. Summary: Reconciler paged the ledger
(`limit 5`, first try, no retry) in its own thread; root received only the
2667-byte child JSON; no `LargeToolResponse`/offload/compaction markers;
run completed with no abort. TASK-09 is therefore **partial**: the 520-row /
341634-byte single-result size is measured at the MCP layer, but a full
≥500-row dump was not pulled into any agent context in this run.
