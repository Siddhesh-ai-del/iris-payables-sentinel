# AP Exception Sweep Report — run 1

- Run started (first event): 2026-12-09T12:20:35.138Z
- Model: openrouter/nemotron-3-ultra-free
- Duration: 186.4s (source elapsed_s)
- Session / turn: 01m9dbz5nvanteb1hvwy757v1d / 01m9dbz5nzvrehmz09q05rckfd
- Source events: full-sweep-result.json (25 events captured)

## How to read this in <2 minutes

- **Released:** none — no approved `erp.release_payment` in this run (no payment released).
- **Blocked / held:** 0 denied gated call(s); 6 exception invoice(s) held (not released): INV-1042, INV-1043, INV-1044, INV-1046, INV-1047, INV-1048.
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
- **INV-1047** (duplicate, PO PO-501): duplicate of INV-1041; same PO/qty/price/amount/GR: qty_invoiced=100, unit_price_invoiced=12, amount_invoiced=1200, goods_receipt_id=GR-9001. Approver: Sarah Linden; recommended: hold.
- **INV-1048** (missing_gr, PO PO-504): no goods receipt: goods_receipt_id=null, qty_received=null; qty_invoiced=300 vs qty_ordered=300. Approver: Marta Kowalski; recommended: hold.

## Actions taken

- No gated payment release, email send, or chase send was taken in this run.
- Drafts created (ungated, not sent): 6 × `inbox.draft_reply` for INV-1042, INV-1043, INV-1044, INV-1046, INV-1047, INV-1048.
- Tool calls captured: 11 total (create_sub_agent ×2, erp.get_purchase_order ×1, sheet.get_goods_receipts ×1, erp.get_ledger_dump ×1, inbox.draft_reply ×6).

## Actions blocked

- Approval-denied gated calls: none captured.
- Payments held (not released) for 6 exception invoice(s): INV-1042 (qty_mismatch), INV-1043 (price_variance), INV-1044 (missing_gr), INV-1046 (qty_mismatch), INV-1047 (duplicate), INV-1048 (missing_gr).

## Approval audit trail

no gated actions in this run — no `tool.approval_required` events were captured and no `erp.release_payment` / `inbox.send_email` / `inbox.send_chase` calls were made.

## Failure & recovery

- no injected failure in this run: no `[INJECT]` markers, tool errors, retries, or fallback were captured in the source events/final text.

## Root final text (verbatim)

Source: run1-final-text.md (supplied --final-text file). Reproduced verbatim below:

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

**Chaser drafts created:** 6 (one per exception invoice)

**Failures & recoveries:** None — both Reconciler and Chaser completed successfully on first attempt.

**Approval audit trail:** No gated tools called (no `erp.release_payment`, `inbox.send_email`, or `inbox.send_chase`). Drafts only, no sends, no releases.

## Run metadata (source)

- Events: 25; tool calls: 11; gated audit rows: 0.
- Classifications source: source reconciler_parsed; Chaser source: source chaser_parsed; final-text source: supplied --final-text file.
- Token usage (summed from model.message events): input 36512, output 6862.

