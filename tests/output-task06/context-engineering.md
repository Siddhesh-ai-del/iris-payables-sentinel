# TASK-09 evidence — large-ledger context handling (partial)

> Why this file lives in `tests/output-task06/` and not
> `.hackathon/evidence/context-engineering.md`: the TASK-06/TASK-09 dispatch
> scoped this agent's writable paths to `reconciler/`, `tests/match.test.js`,
> `tests/output-task06/`, and the two task manifests. The evidence content the
> deck slide needs is below; moving it to `.hackathon/evidence/` is a one-line
> copy for whoever owns that path.

Date: 2026-12-09 ~17:50–17:55 IST. Live run backing this note:
`full-sweep1` on `iris-payables-sentinel` (TrueForge :8790,
`openrouter/nemotron-3-ultra-free`), session
`01m9dbz5nvanteb1hvwy757v1d`, turn `01m9dbz5nzvrehmz09q05rckfd`
(full events in `full-sweep-result.json`, readable transcript in
`full-sweep-transcript.log`).

## Ledger tool result sizes (direct MCP measurement)

Measured via `POST http://127.0.0.1:8791/mcp/erp` `tools/call get_ledger_dump`
(mock MCP :8791, unmodified); raw record in `ledger-measure.json`:

| Call | rows: returned | total_rows | HTTP response bytes |
|---|---|---:|---:|
| `get_ledger_dump {}` (no paging) | 520 | 520 | 341634 |
| `get_ledger_dump {limit:5, offset:0}` | 5 | 520 | 3531 |

- rows: 520 (single tool result when called without `limit`)
- Fixture file `fixtures/erp/ledger.json`: 170494 bytes on disk, 520 rows.

## What the live Reconciler actually consumed

In the live full sweep the Reconciler child thread
(`759ae77f-f49b-48f6-b256-74ad1bfe0daf`, title `Reconciler`) made exactly one
ledger call and it was **paged, on the first try** — no full-dump attempt, no
retry:

```
erp_get_ledger_dump args={"limit": 5, "offset": 0}   (Reconciler thread)
tool.response bytes=1320  {"total_rows":520,"offset":0,"returned":5,"entries":[...5 rows...]}
```

- The ledger bulk stayed in the Reconciler's context: the root thread never
  called `erp.get_ledger_dump`; it received only the child's final JSON
  (2667 bytes, `reconciler-child-output.json`) as the `create_sub_agent` tool
  result. That is the isolation claim, evidenced by thread ids in
  `full-sweep-transcript.log`.
- Marker scan over all run events (case-insensitive): `LargeToolResponse: 0`,
  `offload: 0`, `compaction: 0`, `context_exceeded: 0`, `truncat: 0`. The single
  `compact` hit is the ordinary English word in the root's plan text
  ("return a compact JSON"), not a compaction event. Event types observed:
  `mcp.initialize, model.message, thread.created, thread.done, tool.response,
  turn.created, turn.done` — no compaction/offload event type exists in this run.

## Compaction / abort observation

- **compaction: not triggered. Run outcome: no abort** — turn `state=done`
  in 186.4s (660s probe budget), `thread.done` status `done` for both
  Reconciler and Chaser.
- Context-usage numbers (per `model.message` event `usage.input_tokens`;
  no context-window percentage is exposed by these events):
  root messages 5463 / 7522 / 9797 (final), Reconciler 2416 / 3961 (final),
  Chaser 2700 / 4653 (final). Peak input_tokens in any thread: 9797.
- Honest scope limit: because the Reconciler paged the ledger (`limit 5`)
  exactly as instructed, this run does **not** demonstrate a ≥500-row result
  being digested inside a sub-agent, nor compaction firing. The 520-row /
  341634-byte single-result size above is measured at the MCP layer (direct
  call), not observed inside the agent. A demo beat that needs the full dump
  in-context would have to instruct `get_ledger_dump` with no `limit` — not
  done here (one-sweep budget, no retry needed/used).
