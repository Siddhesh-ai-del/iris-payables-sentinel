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
