---
id: TASK-09
title: Large-ledger context-engineering verification (compaction, no abort)
assignee: eos-backend-engineer
parallel: yes
dependencies: [TASK-06]
---

# TASK-09 — context-engineering-verification

## Description
Capability 04 demo moment: `erp.get_ledger_dump()` returns a ≥500-row table as ONE tool result; Reconciler consumes it off the root context; TrueForge compaction keeps the run alive. P1 formalization of a demo beat shown in deck/video. Parallel-safe: reads run logs/evidence only.

## Requirements
- Record raw result size (bytes + rows) of the ledger tool result in a run log.
- Capture evidence the ledger was digested in Reconciler's context, not the root's (sub-agent transcript excerpt).
- Observe compaction (default-on at 80%) OR run completing without abort — record which happened with context-usage numbers.
- Produce the evidence note the deck's context-engineering slide will cite.
- User (guide) involvement: none required; user may review the evidence note at M2.

## Expected output
`.hackathon/evidence/context-engineering.md` (sizes, transcript excerpts, compaction/abort observation), optional `tests/ledger-context.test.js`

## Acceptance criteria
- [x] Ledger tool result ≥500 rows captured as a single result, size recorded — direct MCP call `get_ledger_dump {}`: rows: 520, 341634 HTTP bytes (limit-5 slice: 3531 bytes); `tests/output-task06/ledger-measure.json`. TASK-09 unpaged probe adds the inside-agent measurement: TrueForge harness reported the same full result as 132053 characters and blocked it (see below)
- [x] Evidence shows Reconciler consumed it off the root context — TASK-06 live run: Reconciler child thread called `erp.get_ledger_dump {limit:5, offset:0}` (1320-byte tool response in its thread; root never called the ledger tool). TASK-09 unpaged probe (session `01m9ddd1afs14jkhvcrdwzydvt`, local fallback): Reconciler child first called `erp.get_ledger_dump {limit:null, offset:0}`, got the 24000-character-limit block notice (457 bytes delivered), retried `{limit:5}` (1320 bytes) and summarized the first 5 rows — all in the child thread; root received only the child's summary
- [x] Run completes with no abort; compaction observed and logged (or "not triggered" documented with context-usage numbers) — compaction **not triggered** in either run, documented: TASK-09 run `done` in 42.1s, 0 compaction/offload/LargeToolResponse markers, peak input_tokens 1848 (Reconciler final) / 3917 (root peak); the mechanism that actually kept the run alive was the 24000-char tool-response guard + child retry, quoted verbatim in the evidence note
- [x] Evidence file exists with raw numbers — `tests/output-task09/context-engineering-evidence.md` (+ raw `unpaged-probe-result.json`/`.log`), copied to `.hackathon/evidence/context-engineering-evidence.md` and `.hackathon/evidence/context-engineering.md`

## Verification method
(to-be-run checks)
```
test -s .hackathon/evidence/context-engineering.md   # exit 0
grep -qE "rows: *[0-9]{3,}" .hackathon/evidence/context-engineering.md   # exit 0
grep -qiE "compaction|no abort" .hackathon/evidence/context-engineering.md   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done — 2026-12-09 (TASK-09 unpaged probe on `iris-payables-sentinel-local-fallback`, session `01m9ddd1afs14jkhvcrdwzydvt`, turn `done` in 42.1s, no abort). The Reconciler child attempted the unpaged full dump (`limit:null`); TrueForge's 24000-character tool-response guard blocked the 132053-character result (457-byte notice + preview delivered, "MUST check whether a parameter can reduce the output size"), the child retried with `limit:5` (1320 bytes) and summarized the first 5 rows in its own thread; root never called the ledger tool. Compaction explicitly not triggered (0 markers; peak input 1848 child / 3917 root) — the observed large-result mechanism is the size guard + retry, not compaction, and the full 520 rows cannot enter a single context under the guard (paging loop would be needed). Evidence: `tests/output-task09/context-engineering-evidence.md` (+ `unpaged-probe-result.json`, `unpaged-probe.log`), copied to `.hackathon/evidence/context-engineering-evidence.md` and `.hackathon/evidence/context-engineering.md`. Honest caveats (child did not itself note the failure in its final text; root made an extra inbox call after the child returned) are documented in the evidence note. Prior partial evidence from the TASK-06 sweep (session `01m9dbz5nvanteb1hvwy757v1d`) retained in `tests/output-task06/`.
