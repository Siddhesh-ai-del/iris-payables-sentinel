# TASK-09 evidence — large-ledger handling in a sub-agent (unpaged probe)

> Formalization of Capability 04 / plan §2.4 demo beat: `erp.get_ledger_dump()`
> returns a ≥500-row table as ONE tool result; does the run survive it without
> overflowing the context? This note replaces the "partial" TASK-06 evidence
> (`tests/output-task06/context-engineering.md`, paged `limit 5` only) with a
> live **unpaged** attempt inside the Reconciler child thread.

Date: 2026-12-09 ~18:15–18:16 IST. Agent:
`iris-payables-sentinel-local-fallback` (`ollama-local/qwen25-7b`, local; no
cloud/OpenRouter quota used). TrueForge `:8790`, mock MCP `:8791` clean
(8 invoices `pending` before and after). Session
`01m9ddd1afs14jkhvcrdwzydvt`, turn `01m9ddd1ak2s2vjq1spp10z5r0`.
Full events: `tests/output-task09/unpaged-probe-result.json`
(transcript: `unpaged-probe.log`, stdout: `unpaged-probe-stdout.log`).
Probe: `/tmp/opencode/task09/probe.py` (copied from TASK-06 probe, adapted:
agent name, prompt, budget 420s). Run finished **state=done in 42.1s,
timed_out=false, no abort, no approval pauses**.

Prompt sent to the root agent (verbatim):

> Spawn a sub-agent named Reconciler. It must first call
> erp.get_ledger_dump() with NO limit parameter (full dump). If the result
> is too large or blocked, it must note the failure, then call
> erp.get_ledger_dump({limit: 5}) and return a short summary of the first
> 5 ledger rows plus what happened with the full dump. Do not call any
> other tools. Do not spawn other agents.

Note on delegation fidelity: the root paraphrased the child input to
"List all mock ERP ledger entries (no limit). If the response is too large
or blocked, note the failure and return instead a short summary of the
first 5 ledger rows. Do not call any other tools." — it dropped the
explicit "then call with limit 5" step. The retry below therefore cannot
be credited to the prompt alone; see the harness instruction it received.

## Raw sizes (full dump)

From `tests/output-task06/ledger-measure.json` (direct MCP measurement,
`POST http://127.0.0.1:8791/mcp/erp tools/call get_ledger_dump`):

| Call | rows: returned | total_rows | HTTP response bytes |
|---|---|---:|---:|
| `get_ledger_dump {}` (no paging) | 520 | 520 | 341634 |
| `get_ledger_dump {limit:5, offset:0}` | 5 | 520 | 3531 |

- rows: 520 in a single tool result when called without `limit`;
  341634 HTTP bytes at the MCP layer.
- The TrueForge harness measured the same full result differently: its
  block notice says **132053 characters** (the tool-result content text it
  would deliver, before JSON-RPC/HTTP wrapper overhead). Both numbers are
  recorded as measured, at their respective layers; do not conflate them.
- Fixture `fixtures/erp/ledger.json` on disk: 170494 bytes, 520 rows.

## Mechanism observed (quoted event content)

Inside the Reconciler child thread
(`41bf66f2-1d9b-4765-b5c9-bce9b438ddd9`, title `Reconciler`), in order:

1. `erp_get_ledger_dump args={"limit":null,"offset":0}` (`call_i8o2atj8`)
   — the unpaged full dump was actually attempted, first try.
2. The `tool.response` delivered to the model was **not** the 520 rows.
   It was a 457-byte harness block notice (verbatim):

   ```
   Content too big (132053 characters; this exceeds the 24000-character tool call response limit). To handle a large tool call it MUST do the following:
   1. It MUST check whether a parameter can reduce the output size.

   Preview (first and last 100 chars):
   {"total_rows":520,"offset":0,"returned":520,"entries":[{"entry_id":"LE-00001","transaction_date":"20
   ...
   ion":"Prepayment amortisation","debit":6988.4,"credit":0,"currency":"USD","reference":"REF-00520"}]}
   ```

3. `erp_get_ledger_dump args={"offset":0,"limit":5}` (`call_3bhmez7q`)
   — the child retried with a reduced-size parameter, exactly as the
   block notice instructed (and as the fallback in the prompt required).
   Delivered response: 1320 bytes, 5 rows (`LE-00001`…`LE-00005`), under
   the 24000-character limit, so it passed through whole.
4. Child final text: a short summary of those first 5 rows
   (LE-00001 Acme debit 362.1; LE-00002 Vertex credit 427.66;
   LE-00003 Vertex debit 5824.09; LE-00004 Northwind debit 2204.24;
   LE-00005 Brightline credit 4567.23). `thread.done` status `done`.

Marker scan over all run events (case-insensitive, in the probe result):
`LargeToolResponse: 0`, `large_tool: 0`, `offload: 0`,
`compaction: 0`, `compact: 0`, `context_exceeded: 0`, `too_large: 0`,
`truncat: 0`, `overflow: 0`, `retry: 0`, `TokenLimit: 0` — the literal
event names do **not** appear. The only `blocked` (3) / `too large` (3)
hits are the words in the prompt/delegation text and the root's reply,
not a system event type named "blocked". Event types observed:
`turn.created:1, mcp.initialize:1, model.message:6, thread.created:1,
tool.response:4, thread.done:1, turn.done:1` — there is **no**
compaction/offload event type in this run. **compaction: not triggered.
Run outcome: no abort** (turn `done` in 42.1s of the 420s budget).

## Context usage (no overflow)

Per `model.message` `usage.input_tokens`:

- Reconciler (child): 1155 → 1335 → **1848 (final)**. The blocked
  full-dump step only raised its message-history tokens to 147; the
  limit-5 step to 660. The 132053-character result never entered the
  child's context — 457 bytes of notice + preview did.
- Root: 3467 → 3917 (peak) → 2050. Peak input_tokens in any thread: 3917.
- Root received the child's summary as the `create_sub_agent` result;
  the root thread never called `erp.get_ledger_dump` itself. The ledger
  work (including the blocked oversize attempt) stayed in the child's
  context — the isolation claim from plan §2.2, now evidenced for the
  unpaged case as well as TASK-06's paged case.

## Honest verdict

**Does this demonstrate large-result handling? Yes — a specific mechanism,
not the one §2.4 names.** What kept the run alive was not compaction: no
compaction event fired and none was needed, because TrueForge's
tool-response size guard (**24000-character limit**) intercepted the
132053-character result before it reached the model, replacing it with a
457-byte notice + first/last-100-char preview and an explicit instruction
to retry with a size-reducing parameter; the child complied (`limit:5`)
and summarized the first 5 rows. Sub-agent isolation kept even that off
the root context. The run completed (`done`, 42.1s) with peak input
1848 tokens in the child — no overflow, no abort, no loss of the run.

Caveats / what remains unproven:

- **Compaction (default-on at 80%) was not observed firing** — with the
  24000-char guard active, a single tool result cannot inflate context
  toward 80% in one step, so this probe cannot demonstrate compaction.
  Deck/video wording must say "large-tool-result guard + retry kept the
  run alive", not "compaction fired" / "compaction kept the run alive".
  (TASK-06's cloud run likewise recorded compaction not triggered,
  peak 9797 tokens.)
- **The full 520 rows were not digested in-context** — by design of the
  guard, they cannot be in one result (132053 chars > 24000 limit).
  Digesting all 520 would need a paging loop (`limit`+`offset` batches),
  not demonstrated here.
- **The child did not explicitly note the failure in its own final text**
  (it just summarized the 5 rows). The framing "encountered an issue
  when attempting to fetch the full dump" appears in the *root's* reply,
  which inferred it. Partial credit only on "note the failure".
- **Root disobeyed "Do not call any other tools"**: after the child
  returned, the root called `inbox_list_invoices {}` (7084 bytes) and
  summarized the inbox — extra, unrelated to the ledger task, though
  harmless here (read-only; 8 invoices still `pending` after; no gated
  sends/releases, no other sub-agents spawned). The *child* obeyed:
  its only calls were the two `erp_get_ledger_dump` calls.
- One run only (local qwen2.5-7b), first attempt succeeded — no retry of
  the probe itself was needed. Reliability of the child retry with a
  weaker/stronger model is not characterised beyond this capture.

## Acceptance-criteria mapping (TASK-09)

- ≥500-row single result, size recorded: **yes** — rows: 520,
  341634 HTTP bytes direct MCP (TASK-06 measure); 132053 chars as
  measured by the harness inside the agent run.
- Reconciler consumed it off the root context: **yes, unpaged attempt** —
  `limit:null` call + blocked response + `limit:5` retry all in the
  Reconciler thread; root received only the child's summary text.
- Run completes, no abort; compaction observed or "not triggered"
  documented with numbers: **yes** — `done` in 42.1s, compaction
  explicitly not triggered (0 markers), token usage above; the actual
  large-result mechanism (24000-char guard + retry) quoted verbatim.
- Evidence file with raw numbers: this file (+ raw
  `unpaged-probe-result.json` / `.log` alongside it).
