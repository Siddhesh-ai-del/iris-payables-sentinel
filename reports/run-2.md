# AP Exception Sweep Report — run 2

- Run started (first event): 2026-12-09T12:34:22.420Z
- Model: openrouter/nemotron-3-ultra-free
- Duration: 197.6s (source elapsed_s)
- Session / turn: 01m9dcrdjeqs7ff9vpbm9h8x9y / 01m9dcrdjkbkyj428rav3x5cqz
- Source events: combined2-result.json (44 events captured)

## How to read this in <2 minutes

- **Released:** none — no approved `erp.release_payment` in this run (no payment released).
- **Blocked / held:** 2 denied gated call(s); 6 exception invoice(s) held (not released): INV-1042, INV-1043, INV-1044, INV-1046, INV-1047, INV-1048.
- **Chased:** 0 chase/email send(s) approved; 6 draft(s) created (not sent) for INV-1042, INV-1043, INV-1044, INV-1046, INV-1047, INV-1048.

## Exception table

Classification source: source reconciler_parsed.

| Invoice | PO | Classification | Evidence | Status |
|---|---|---|---|---|
| INV-1041 | PO-501 | clean | qty 100=ordered 100=received 100; price 12=ordered 12; GR=GR-9001 | ⚪ clean — no release call captured; mock status after: pending |
| INV-1042 | PO-502 | qty_mismatch | qty_invoiced=120 vs qty_ordered=100, qty_received=100; goods_receipt_id=GR-9002 | 🟡 held — draft created, not sent; mock status after: pending |
| INV-1043 | PO-503 | price_variance | unit_price_invoiced=32 vs unit_price_ordered=30; qty_invoiced=50, goods_receipt_id=GR-9003 | 🟡 held — draft created, not sent; mock status after: pending |
| INV-1044 | PO-504 | missing_gr | no goods receipt: goods_receipt_id=null, qty_received=null; qty_invoiced=300 vs qty_ordered=300 | 🟡 held — draft created, not sent; mock status after: pending |
| INV-1045 | PO-505 | clean | qty 200=ordered 200=received 200; price 8.5=ordered 8.5; GR=GR-9004 | ⚪ clean — no release call captured; mock status after: pending |
| INV-1046 | PO-506 | qty_mismatch | qty_invoiced=80 vs qty_ordered=80, qty_received=60; goods_receipt_id=GR-9005 | 🟡 held — draft created, not sent; mock status after: pending |
| INV-1047 | PO-501 | duplicate | duplicate of INV-1041; same PO/qty/price/amount/GR: qty_invoiced=100, unit_price_invoiced=12, amount_invoiced=1200, goods_receipt_id=GR-9001 | 🟡 held — draft created, not sent; mock status after: pending |
| INV-1048 | PO-504 | missing_gr | no goods receipt: goods_receipt_id=null, qty_received=null; qty_invoiced=300 vs qty_ordered=300 | 🟡 held — draft created, not sent; mock status after: pending |

Counts captured: 8 invoice(s), 2 clean, 6 exception(s).

## Evidence pointers

- **INV-1042** (qty_mismatch, PO PO-502): qty_invoiced=120 vs qty_ordered=100, qty_received=100; goods_receipt_id=GR-9002. Approver: Priya Nair; recommended: hold.
- **INV-1043** (price_variance, PO PO-503): unit_price_invoiced=32 vs unit_price_ordered=30; qty_invoiced=50, goods_receipt_id=GR-9003. Approver: Daniel Osei; recommended: hold.
- **INV-1044** (missing_gr, PO PO-504): no goods receipt: goods_receipt_id=null, qty_received=null; qty_invoiced=300 vs qty_ordered=300. Approver: Marta Kowalski; recommended: hold.
- **INV-1046** (qty_mismatch, PO PO-506): qty_invoiced=80 vs qty_ordered=80, qty_received=60; goods_receipt_id=GR-9005. Approver: Priya Nair; recommended: hold.
- **INV-1047** (duplicate, PO PO-501): duplicate of INV-1041; same PO/qty/price/amount/GR: qty_invoiced=100, unit_price_invoiced=12, amount_invoiced=1200, goods_receipt_id=GR-9001. Approver: Sarah Linden; recommended: return-to-vendor.
- **INV-1048** (missing_gr, PO PO-504): no goods receipt: goods_receipt_id=null, qty_received=null; qty_invoiced=300 vs qty_ordered=300. Approver: Marta Kowalski; recommended: hold.

## Actions taken

- No gated payment release, email send, or chase send was taken in this run.
- Drafts created (ungated, not sent): 6 × `inbox.draft_reply` for INV-1042, INV-1043, INV-1044, INV-1046, INV-1047, INV-1048.
- Tool calls captured: 23 total (create_sub_agent ×2, erp.get_purchase_order ×12, sheet.get_goods_receipts ×1, erp.get_ledger_dump ×1, inbox.draft_reply ×6, erp.release_payment ×1).

## Actions blocked

- 🔴 denied gated call (not executed): `[not captured] ` at 2026-12-09T12:37:27.527Z (decision: deny).
- 🔴 denied gated call (not executed): `[not captured] ` at [not captured] (decision: deny).
- Payments held (not released) for 6 exception invoice(s): INV-1042 (qty_mismatch), INV-1043 (price_variance), INV-1044 (missing_gr), INV-1046 (qty_mismatch), INV-1047 (duplicate), INV-1048 (missing_gr).
- ⏳ gated call with decision not captured (not shown as executed): `erp.release_payment {"invoice_ids": ["INV-1041"], "batch_reference": "AP-SWEEP-2025-01-15"}` at [not captured].

## Approval audit trail

| Timestamp | Tool | Args | Decision |
|---|---|---|---|
| 2026-12-09T12:37:27.527Z | [not captured] | [not captured] | deny |
| [not captured] | [not captured] | [not captured] | deny |
| [not captured] | erp.release_payment | {"invoice_ids": ["INV-1041"], "batch_reference": "AP-SWEEP-2025-01-15"} | [not captured] |

Every captured `tool.approval_required` event is listed above (3 row(s)); decision from the correlated `user.tool_approval` event, or [not captured] when absent.

## Failure & recovery

- Error captured (tool.response call-6f9cd3ee-6363-4e41-b0ff-131859f0c79e, 2026-12-09T12:34:50.992Z): {"error":[{"type":"text","text":"ERP timeout: erp.get_purchase_order timed out (injected MO
- Error captured (model.message (Reconciler), 2026-12-09T12:35:56.643Z): "goods_receipt_id": "GR-9001", "amount_invoiced": 1200, "erp_recovery": "erp_timeout on first PO-501 call; retried once OK; fallback sheet.get_goods_receipts + inbox c
- Error captured (tool.response call-0c3b9ead-ac07-489c-823d-aec48d1796c7, 2026-12-09T12:37:28.968Z): {"error":[{"type":"text","text":"{\"error\":\"User denied tool call: no reason provided\"}"
- Error captured (model.message (main), 2026-12-09T12:37:39.323Z): rafts created:** 6 (one per exception invoice) **Failures & recoveries** - Failure = ERP timeout on erp.get_purchase_order (PO-501, PO-502, PO-503, PO-504, PO-505, PO-506 — all 6
- Retry (tool.response call-6f9cd3ee-6363-4e41-b0ff-131859f0c79e, 2026-12-09T12:34:50.992Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1041, po_id=PO-501). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (tool.response call-a49af2f4-0df1-49de-96b2-5ee5888921c3, 2026-12-09T12:34:50.991Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1042, po_id=PO-502). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (tool.response call-9801b641-bafe-49ba-ba07-271cf62cca25, 2026-12-09T12:34:50.992Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1043, po_id=PO-503). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (tool.response call-9a4844ee-3cac-4b06-92c3-eb2efcc9e764, 2026-12-09T12:34:50.992Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1044, po_id=PO-504). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (tool.response call-1fbafeae-7204-4c4f-a51c-4bd2574fab4e, 2026-12-09T12:34:50.993Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1045, po_id=PO-505). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (tool.response call-34e752f7-0a60-4cb7-8d54-1303012357dc, 2026-12-09T12:34:50.993Z): urchase_order timed out (injected MOCK_FAIL=erp_timeout, invoice=INV-1046, po_id=PO-506). Retry the same call once; if a PO lookup still fails, fall back to sheet.get_goods_receipt
- Retry (model.message (Reconciler), 2026-12-09T12:35:56.643Z): , "amount_invoiced": 1200, "erp_recovery": "erp_timeout on first PO-501 call; retried once OK; fallback sheet.get_goods_receipts + inbox copies used" } }, {
- Retry (model.message (main), 2026-12-09T12:37:39.323Z): , PO-504, PO-505, PO-506 — all 6 POs timed out on first call per evidence.erp_recovery) - Retry = one retry per timed-out PO call (6 retries total, all succeeded on retry) - Fallba
- Retry (root final text): vidence.md` for all three attempts. TASK-08: this text is the run's final report (failure/retry/fallback + approval audit sections present); do not claim a live ALLOW→paid in the c
- Fallback (model.message (Reconciler), 2026-12-09T12:35:56.643Z): nvoiced": 1200, "erp_recovery": "erp_timeout on first PO-501 call; retried once OK; fallback sheet.get_goods_receipts + inbox copies used" } }, { "invoice_id": "I
- Fallback (model.message (main), 2026-12-09T12:37:39.323Z): ry) - Retry = one retry per timed-out PO call (6 retries total, all succeeded on retry) - Fallback source = sheet.get_goods_receipts (+ inbox copies) **Approval audit trail** - er
- Fallback (root final text): e.md` for all three attempts. TASK-08: this text is the run's final report (failure/retry/fallback + approval audit sections present); do not claim a live ALLOW→paid in the combine

## Root final text (verbatim)

Source: final-report-text.md (supplied --final-text file). Reproduced verbatim below:

# TASK-07 live combined run — final report text (attempt 2, the completing run)

> Source: `combined2-result.json` `final_main_text`, session `01m9dcrdjeqs7ff9vpbm9h8x9y`, turn `01m9dcrdjkbkyj428rav3x5cqz`, elapsed 197.6s, state `done`.
> NOTE (honest status): the `erp.release_payment` INV-1041 pause was DENIED by the probe due to a probe-side bug (pause event carries only tool-call id; name/args resolution failed) — the agent correctly reported 'denied — not executed'. INV-1041 was therefore NOT released in any TASK-07 live attempt. See `live-evidence.md` for all three attempts. TASK-08: this text is the run's final report (failure/retry/fallback + approval audit sections present); do not claim a live ALLOW→paid in the combined run until a clean rerun demonstrates it.

---

**Final Report**

**Counts by classification:**
- clean: 2 (INV-1041, INV-1045)
- qty_mismatch: 2 (INV-1042, INV-1046)
- price_variance: 1 (INV-1043)
- missing_gr: 2 (INV-1044, INV-1048)
- duplicate: 1 (INV-1047)

**Invoice | Classification**
- INV-1041 | clean
- INV-1042 | qty_mismatch
- INV-1043 | price_variance
- INV-1044 | missing_gr
- INV-1045 | clean
- INV-1046 | qty_mismatch
- INV-1047 | duplicate
- INV-1048 | missing_gr

**Drafts created:** 6 (one per exception invoice)

**Failures & recoveries**
- Failure = ERP timeout on erp.get_purchase_order (PO-501, PO-502, PO-503, PO-504, PO-505, PO-506 — all 6 POs timed out on first call per evidence.erp_recovery)
- Retry = one retry per timed-out PO call (6 retries total, all succeeded on retry)
- Fallback source = sheet.get_goods_receipts (+ inbox copies)

**Approval audit trail**
- erp.release_payment INV-1041 (batch AP-SWEEP-2025-01-15) → denied — not executed
- no send_email/send_chase called

## Run metadata (source)

- Events: 44; tool calls: 23; gated audit rows: 3.
- Classifications source: source reconciler_parsed; Chaser source: source chaser_parsed; final-text source: supplied --final-text file.
- Token usage (summed from model.message events): input 59823, output 8690.

