---
id: TASK-08
title: Final report artifact (<2 min read) + approval audit trail
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-06]
---

# TASK-08 — final-report-artifact

## Description
Report artifact a judge reads in under 2 minutes (workflow step 7; rubric Report & UX 10): exception table, evidence, actions taken/blocked, approval audit trail.

## Requirements
- Written to `reports/latest.md`, with per-run copies `reports/run-<n>.md`.
- Required sections: exception table (all 8 invoices), evidence pointers, actions taken vs blocked, approval audit trail (each gated call: tool name, args, Allow/Deny, timestamp), failure/recovery note (from TASK-07).
- Readable top-to-bottom in <2 minutes; key rows (released / blocked / chased) visually highlighted.
- User (guide) involvement: human timed read <2 min (plan §4 M2 acceptance) — user performs and times the read, records who + duration.

## Expected output
`reports/latest.md`, `reports/run-*.md`, `tests/report.test.js`

## Acceptance criteria
- [x] Report file exists with all 5 required sections
- [x] Approval audit trail lists every `erp.release_payment` / `inbox.send_email` / `inbox.send_chase` decision
- [x] Exception table covers all 8 invoices
- [ ] User timed read completed in <2 min (recorded with name + duration) — pending user timed read

## Verification method
(to-be-run checks)
```
test -s reports/latest.md   # exit 0
grep -c "^|" reports/latest.md   # ≥9 (header + separator + 8 rows)
grep -qi "approval audit" reports/latest.md   # exit 0
node tests/report.test.js   # exit 0
# timed human read: user reads reports/latest.md, records duration <120 s
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done (except user timed read + TASK-07 run-2 regeneration follow-up) — 2026-12-09. No TrueForge agent session was started by this task (TASK-07's live run was not disturbed); the generator was built and verified purely from captured data.

Implemented `harness/report.js` (zero deps, Node): CLI `node harness/report.js --events <run-result.json> [--final-text <file>] --out reports/latest.md [--run N]` (per-run copy `run-<N>.md` written beside `--out`). Parses the TASK-06 wrapper/event shape (`events[]` with `model.message`/`thread.created`/`thread.done`/`tool.response`, `reconciler_parsed`, `chaser_parsed`, `final_main_text`, `tool_calls`, `gated_send_or_release_calls`, `pauses_denied`, `elapsed_s`) and, defensively, bare events arrays / events-only captures (classifications then come from the Reconciler `thread.done` output) and `tool.approval_required` + `user.tool_approval` decisions correlated by `tool_call_id` (FIFO fallback), merged with wrapper `pauses_denied`/`gated_send_or_release_calls` without duplication. Nothing is invented: absent classifications/evidence/actions render as `[not captured]`.

Generated `reports/latest.md` + `reports/run-1.md` from TASK-06's real run (`--events tests/output-task06/full-sweep-result.json --final-text <root final text extracted from its final_main_text field> --run 1`; session `01m9dbz5nvanteb1hvwy757v1d`, model `openrouter/nemotron-3-ultra-free`, 186.4s, 25 events): exception table = all 8 invoices with captured Reconciler classifications/evidence (2 clean, 2 qty_mismatch, 1 price_variance, 2 missing_gr, 1 duplicate), 6 Chaser drafts held/not sent, approval audit trail honestly states no gated actions in this run (0 gated calls captured), failure section states no injected failure in this run, root final text reproduced verbatim. Sections: How to read (<2 min, released/blocked/chased highlights) · Exception table · Evidence pointers · Actions taken · Actions blocked · Approval audit trail · Failure & recovery · Root final text (verbatim) · Run metadata.

`tests/report.test.js` (TDD: written first, RED exit 1 with harness absent, then GREEN): builds a TEMP report from the TASK-06 capture and asserts non-empty, pipe rows ≥9, all required sections, all 8 invoice ids, per-invoice captured classifications, no fabricated release (INV-1041/INV-1045 not shown released; audit says no gated actions), plus a clearly-labelled synthetic unit fixture for the approval parser only (allow `erp.release_payment` + deny `inbox.send_chase` rows render in audit/actions sections; never written to `reports/`).

Verification (actual):
```
test -s reports/latest.md            # exit 0
grep -c "^|" reports/latest.md       # 10 (≥9)
grep -qi "approval audit" reports/latest.md   # exit 0
node tests/report.test.js            # exit 0, PASS (all checks)
diff reports/latest.md reports/run-1.md       # identical
```
Additional read-only robustness checks (temp only, not committed): events-only capture still yields all 8 classifications from `thread.done`; a failure-marked synthetic events file renders `[INJECT]`/retry/fallback rows in Failure & recovery.

Follow-ups (honest, unresolved):
1. User timed read <2 min: pending user timed read (record name + duration in this Status when done) — AC above left unchecked.
2. TASK-07 run-2 regeneration: at status-writing time `tests/output-task07/` contained no `final-report-text.md`/events yet (parallel TASK-07 still running), so `reports/run-2.md` was NOT generated from partial data. When TASK-07's capture is complete, regenerate read-only with: `node harness/report.js --events tests/output-task07/<result>.json --final-text tests/output-task07/final-report-text.md --out reports/latest.md --run 2` (also writes `reports/run-2.md`), then re-run the verification block above.
