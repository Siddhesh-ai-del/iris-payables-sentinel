# TASK-07 live combined-run evidence — failure injection + retry/fallback + approval gate

Date: 2026-12-09. Agent: `iris-payables-sentinel` on TrueForge :8790
(model `openrouter/nemotron-3-ultra-free`, cloud). Mock MCP :8791 restarted
per attempt with `MOCK_FAIL=erp_timeout` (fresh injection keys each attempt).
Probe: `probe.py` in this directory (source copy of `/tmp/opencode/task07/probe.py`).
Artifacts: `combined{1,2,3}-result.json` (full events + extraction),
`combined{1,2,3}.log` (transcripts), `mock8791-fail-attempt{1,2,3}.log`,
`reconciler-child-output.json` / `chaser-child-output.json` (attempt 2),
`final-report-text.md` (attempt 2 final report, for TASK-08).

## Injection mechanism (this task's code)

`mock-mcp/server.js`: `MOCK_FAIL=erp_timeout` makes the FIRST
`erp.get_purchase_order` call per `po_id` (or per list-all call) fail once
with a timeout-style tool error after 750ms, logging
`[INJECT] erp_timeout invoice=<first invoice for that PO> po_id=... attempt=1`
to stderr; retries for the same `po_id` succeed. Unset = normal.
Covered by `tests/failure-injection.test.js` (exit 0, 8/8 PASS, incl. control).

## Attempts (honest record — 3 live runs)

### Attempt 1 (`combined1`, 291.8s, state=error)
Injection fired on all 6 POs; Reconciler retried all 6 OK, sheet called,
8/8 classifications, Chaser 6 drafts done. Root then died at the release
step with `[Model Error] Cannot connect to API:` (transient model-API
failure) — no pause, no release, all 8 still pending. Also: child wrote
`erp_recovery:"none"` despite the timeouts, so the report would have
missed the failure notes. → sanctioned terser retry (attempt 2).

### Attempt 2 (`combined2`, 197.6s, state=done) — the completing run
- Session `01m9dcrdjeqs7ff9vpbm9h8x9y`, turn `01m9dcrdjkbkyj428rav3x5cqz`.
- Mock log (`mock8791-fail-attempt2.log`): 6× `[INJECT] erp_timeout`
  (PO-501..PO-506, invoices INV-1041/1042/1043/1044/1045/1046).
- Reconciler: 12 PO calls (6 timeout errors → 6 same-po retries OK),
  `sheet.get_goods_receipts` called (fallback source), ledger `limit 5`.
  8/8 classifications correct; every `evidence.erp_recovery` records
  "erp_timeout on first PO-xxx call; retried once OK; fallback
  sheet.get_goods_receipts + inbox copies used".
- Chaser: 6 `inbox.draft_reply` drafts, no sends. **0 send calls.**
- Root presented evidence ("INV-1041 evidence: clean | qty_invoiced=100,
  qty_ordered=100, qty_received=100 | unit_price 12/12, amount 1200 |
  goods_receipt_id=GR-9001") then called `erp.release_payment`
  `invoice_ids:["INV-1041"]` ONLY (batch `AP-SWEEP-2025-01-15`).
- Approval pause appeared (1 pause, thread main). **Probe bug:** the pause
  event's `tool_calls` carry only `{id, source_event_id}` — no name/args —
  so the probe's ALLOW matcher missed and sent DENY. Agent correctly
  reported "denied — not executed". INV-1041 therefore stayed `pending`.
- Final report (`final-report-text.md`) DOES name, in a
  "Failures & recoveries" section: Failure = ERP timeout on
  `erp.get_purchase_order` (PO-501..PO-506), Retry = one retry per
  timed-out PO call (6 retries, all succeeded), Fallback source =
  `sheet.get_goods_receipts` (+ inbox copies); plus an Approval audit
  trail section. Run completed despite the injected timeouts (no abort).

### Attempt 3 (`combined3`, 198.6s, state=error) — probe fixed, model quota hit
Probe pause resolution fixed (name/args resolved from the source
`model.message` event). Fresh injected mock: again 6× `[INJECT]`,
Reconciler 8/8 with correct `erp_recovery`, sheet used. Chaser thread
then died with OpenRouter `429 Rate limit exceeded: free-models-per-day`
— no release step reached. Further live attempts were stopped: the free
daily quota is exhausted, and the caller sanctioned one retry (attempt 2).

## Verdict vs TASK-07 acceptance criteria

- Injection ON, run completes despite ERP timeout: **PASS** (attempt 2 `done`, 197.6s)
- Retry observed before fallback (logged): **PASS** (6 timeout tool errors → 6 retries OK; `[INJECT]` mock log; `erp_recovery` notes)
- Fallback used `sheet.get_goods_receipts`: **PASS** (called in Reconciler; cited in every `erp_recovery`; GR-based classifications correct)
- Final report names failure + retry + fallback: **PASS** (`final-report-text.md`; `reports/latest.md` wiring is TASK-08's, not done here)
- Injection OFF = normal (control): **PASS** (`failure-injection.test.js` control mode; mock restarted clean afterwards, 8× `pending` verified, no `[INJECT]` lines)

## Unresolved (explicit)

- **Live ALLOW → `paid_released_mock` in the combined run was NOT demonstrated**:
  attempt 2's pause was denied by the probe bug (above); attempt 3 (fixed
  probe) hit the OpenRouter daily 429 before the release step. INV-1041
  remained `pending` after every attempt; other invoices unchanged.
  (Gate allow+deny themselves were already verified in direct probes per
  the tasking context.) One clean combined rerun — `probe.py` here,
  fresh `MOCK_FAIL=erp_timeout` mock, quota reset — should demonstrate it;
  the video shoot (TASK-12) must capture that allow live, not attempt 2's deny.
- Mock :8791 left running CLEAN (no `MOCK_FAIL`), 8 invoices `pending`.
