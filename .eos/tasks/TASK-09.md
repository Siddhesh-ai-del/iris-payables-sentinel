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
- [x] Ledger tool result ≥500 rows captured as a single result, size recorded — direct MCP call `get_ledger_dump {}`: rows: 520, 341634 HTTP bytes (limit-5 slice: 3531 bytes); `tests/output-task06/ledger-measure.json`. NOTE: measured at MCP layer, not inside an agent context (partial — see Status)
- [x] Evidence shows Reconciler consumed it off the root context — live run: Reconciler child thread called `erp.get_ledger_dump {limit:5, offset:0}` (1320-byte tool response in its thread; root never called the ledger tool and received only the 2667-byte child JSON). Caveat: paged slice, not the full 520-row dump
- [x] Run completes with no abort; compaction observed and logged (or "not triggered" documented with context-usage numbers) — compaction **not triggered**, documented: 0 compaction/offload/LargeToolResponse markers, turn `done` in 186.4s, peak input_tokens 9797 (root final) / 3961 (Reconciler final)
- [x] Evidence file exists with raw numbers — `tests/output-task06/context-engineering.md` (the dispatch scoped writable paths to `tests/output-task06/`; copy to `.hackathon/evidence/` remains for that path's owner)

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
partial — 2026-12-09 (evidence captured within the TASK-06 live full sweep, session `01m9dbz5nvanteb1hvwy757v1d`). Done: 520-row ledger single-result size measured (341634 bytes direct MCP), Reconciler-thread-only ledger consumption shown in transcript (paged `limit 5`, first try, no retry), run completed no-abort with compaction explicitly not triggered and per-message token usage recorded — all in `tests/output-task06/context-engineering.md` (+ `ledger-measure.json`, `full-sweep-result.json`). Remaining for full completion: a run that pulls the unpaged ≥500-row dump into a sub-agent context (and/or observes compaction firing), and copying the evidence note to `.hackathon/evidence/context-engineering.md` (outside this dispatch's writable paths).
