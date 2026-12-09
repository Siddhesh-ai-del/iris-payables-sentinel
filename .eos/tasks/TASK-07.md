---
id: TASK-07
title: Failure injection #1 + recovery path (retry/fallback, surfaced in report)
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-06]
---

# TASK-07 — failure-injection-recovery

## Description
P0 safety item (rubric Safety 20): one injected failure — ERP tool timeout — with retry then fallback to the sheet source, visibly surfaced in the final report. Video beat 4 depends on this.

## Requirements
- Injection mechanism on the mock server: env flag (e.g. `MOCK_FAIL=erp_timeout`) making `erp.get_purchase_order` (and/or `erp.get_ledger_dump`) time out / error.
- Recovery: agent retries once, then falls back to the sheet source `sheet.get_goods_receipts` (plus inbox copies) to continue matching; the run must NOT abort.
- Final report includes an explicit row/section: what failed, retry count, fallback source used.
- User (guide) involvement: none for implementation; user watches one injected run at the M2 review to confirm the recovery is visible.

## Expected output
`mock-mcp/server.js` (failure-injection hook), `tests/failure-injection.test.js`, failure section wired into the report artifact (TASK-08)

## Acceptance criteria
- [x] With injection ON, the run completes despite the ERP timeout (no abort) — attempt 2 `done` in 197.6s despite 6 injected timeouts (attempts 1/3 died on model-API errors: transient connect error, then OpenRouter daily 429)
- [x] Retry observed before fallback (logged) — 6 timeout errors → 6 same-po retries OK; `[INJECT]` mock log + per-invoice `erp_recovery` notes
- [x] Fallback used `sheet.get_goods_receipts` — called by Reconciler; cited in every `erp_recovery`; GR-based classifications 8/8 correct
- [x] Final report names the failure, the retry, and the fallback source — attempt-2 final report "Failures & recoveries" section, saved to `tests/output-task07/final-report-text.md` (`reports/latest.md` production is TASK-08)
- [x] With injection OFF, run behaves normally (control) — `failure-injection.test.js` control PASS; mock restarted clean, 8× `pending` verified

## Verification method
```
node tests/failure-injection.test.js   # exit 0 (8/8 PASS: inject+retry+sheet+log, control)
grep -qi "timeout" tests/output-task07/final-report-text.md && grep -qi "fallback" tests/output-task07/final-report-text.md   # exit 0
# live combined runs (3 attempts, honest record): tests/output-task07/live-evidence.md
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done-with-caveats (2026-12-09) — injection hook + zero-dep test + live evidence shipped. Caveat: the combined live run's approval pause was reached and presented with evidence (attempt 2, INV-1041 only), but the probe DENIED it due to a probe-side bug (pause events carry only tool-call id), and the fixed-probe rerun (attempt 3) hit the OpenRouter free daily 429 before the release step. INV-1041 was NOT paid in any TASK-07 live attempt; one clean combined rerun (probe fixed, quota reset) must demonstrate ALLOW→paid_released_mock — see `tests/output-task07/live-evidence.md`. Mock :8791 left clean, 8 pending.
