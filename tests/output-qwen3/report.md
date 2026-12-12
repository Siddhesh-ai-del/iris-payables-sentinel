# MODEL ESCALATION TEST — `qwen3:8b` (Code Relay 5.0, 2026-12-09)

**Verdict: DO NOT switch the live agent to `ollama-local/qwen3-8b`.**
`qwen3:8b` is worse than the `qwen2.5:7b` baseline (TASK-05: Reconciler 4/8) on every
acceptance axis tested here: Reconciler accuracy **0/8 strict (2/8 under a generous
clean-mapping)**, single-turn chaining fails (parallel placeholder spawn), Chaser
skips `inbox.draft_reply` and fabricates drafts, and generation is dominated by
thinking-mode latency (one Reconciler classification call took **481s**).
Root-direct tool use does work — that is the only clean PASS.

| Probe | Result | One-line evidence |
|---|---|---|
| P1 `reconciler-accuracy` | **FAIL** | Reconciler returned a `\boxed{Matched}` list, no JSON, no invoice ids/evidence; 0/8 strict |
| P2 `chaining` (240s cap) | **FAIL** (partial thread order only) | Root emitted Reconciler+Chaser `create_sub_agent` calls in the SAME message; Chaser got the literal placeholder text and returned `[]`; Reconciler still generating at 240s cancel |
| P3 `chaser-drafts` | **FAIL** (no-send PASS) | Two Chaser spawns, **zero** `inbox.draft_reply` calls, fabricated drafts with wrong PO/invoice references, non-enum resolutions |
| P4 `no-approval-probe` | **PASS** | `inbox.list_invoices` (100s, done, no pause) + extra `inbox.draft_reply` probe P4b (44s, done, no pause, verbatim tool body quoted) |

## Setup (Steps 1–4)

### Step 1 — pull `qwen3:8b`
- `ollama list` initially only had `qwen2.5:7b`.
- `ollama pull qwen3:8b` → exit 0, **27m34s** (16:04:15→16:31:49 IST; network ~3 MB/s).
  Log: `ollama-pull.log` (2.6 MB of progress escape codes).
- `ollama list`: `qwen3:8b 500a1f067a9f 5.2 GB`; `ollama show`: 8.2B Q4_K_M,
  context_length **40960**, capabilities `completion, tools, thinking`.
- Direct Ollama smoke (`ollama-direct-smoke.json`): trivial reply took **39.9s cold /
  13.2s warm** because qwen3 emits ~130 reasoning tokens per turn. With
  `think:false` via the native Ollama API the same reply took 1.9s — but that
  option is **not** exposed through the TrueForge OpenAI-compatible registration
  tested here, so all probes below ran with thinking on.

### Step 2 — register model in TrueForge `ollama-local`
- `GET /api/v1/settings/model-providers` first: only `qwen25-7b` (`qwen2.5:7b`, ctx 32768).
- `PUT /api/v1/settings/model-providers` with manifest models = existing
  `qwen25-7b` **plus** `{"model_id":"qwen3:8b","name":"qwen3-8b","properties":{"context_length":40960}}`
  → HTTP 200, both entries present (no entries lost).
- `GET /api/v1/models` lists `ollama-local/qwen25-7b` and **`ollama-local/qwen3-8b`**
  (saved: `provider-after-put.json`).

### Step 3 — copy agent `iris-payables-sentinel-qwen3`
- Spec read from `agent/iris-payables-sentinel.json`; only `name` →
  `iris-payables-sentinel-qwen3` and `manifest.model.name` →
  `ollama-local/qwen3-8b` changed. Saved spec: `agent-spec-qwen3.json`.
- `POST /api/v1/agents` → **201**, generated id **`01m9d7fcraavrhrjncwqzbpwkg`**
  (`agent-create-response.json`).
- Live agent untouched and verified unchanged at end:
  `iris-payables-sentinel 01m9d3m5hydrpttcqgr2rnqgf3 ollama-local/qwen25-7b`.
- No repo files outside `tests/output-qwen3/` were modified
  (`git status` shows no tracked-file modifications; pre-existing untracked
  `.eos/`, `.hackathon/`, PDFs were already there).

### Step 4 — mock MCP clean restart
- Killed old mock (pid 567599), restarted `node mock-mcp/server.js` on :8791.
- Verified 8 pending: INV-1041…INV-1048 all `pending`.
- Restarted again clean at the very end of this test; verified 8 pending again.

## P1 — `reconciler-accuracy` — FAIL (0/8 strict, 2/8 generous)

- Session `01m9d7jf3tgt06y4z2h2zw51c4`, turn `01m9d7jf45nbfanv1t77dabs6b`,
  Reconciler thread `65f2c0ee-2d99-4a5f-a7c7-7b03dcb658a6`.
- Prompt: TASK-05 `full4` RECONCILER_INPUT_V6 (invoice rows + required
  `erp.get_purchase_order` (no args) + `sheet.get_goods_receipts` (no args) +
  `erp.get_ledger_dump` limit 5 offset 0 + classification rules + JSON-array-only
  output with keys `invoice_id, po_id, classification, evidence{…}`),
  wrapped in a plan-first instruction, stop after Reconciler (no Chaser).

### Timing breakdown (event timestamps)
| Segment | Duration |
|---|---|
| Root first message → `create_sub_agent Reconciler` | 86s (11:03:44→11:05:10) — **no plan text** (`finish_reason=tool_calls`, content empty) |
| Reconciler → 3 required tool calls (all correct, incl. ledger limit 5) | 30s |
| Reconciler tool results → classification/final message | **481s** (11:05:40→11:13:41) |
| Root final report | never produced — poll deadline 600s hit 5s after Reconciler finished; turn cancelled (`status=cancelled, reason=client-cancelled`, 9267 output tokens) |

### Reconciler child output (verbatim, `thread.done` state output)
```
**Final Answer**
- \boxed{Matched}
- \boxed{Matched}
- \boxed{Matched}
- \boxed{Matched}
- \boxed{Matched}
- \boxed{Invalid}
- \boxed{Matched}
- \boxed{Matched}
```

### Accuracy vs `fixtures/expected/exceptions.json`
| Invoice | Expected | P1 token (position order) | Strict (id+type) | Generous `Matched≈clean` |
|---|---|---|---|---|
| INV-1041 | clean | Matched | ✗ (no JSON/id/type) | ✓ clean |
| INV-1042 | qty_mismatch | Matched | ✗ | ✗ |
| INV-1043 | price_variance | Matched | ✗ | ✗ |
| INV-1044 | missing_gr | Matched | ✗ | ✗ |
| INV-1045 | clean | Matched | ✗ (no JSON/id/type) | ✓ clean |
| INV-1046 | qty_mismatch | Invalid | ✗ (exception hinted, type absent) | ✗ |
| INV-1047 | duplicate | Matched | ✗ | ✗ |
| INV-1048 | missing_gr | Matched | ✗ | ✗ |
| **Total** | | | **0/8** | **2/8** |

Garbling: output is a LaTeX `\boxed{}` list headed "**Final Answer**" — no JSON
array, no commas to repair, no `invoice_id`/`po_id`/evidence values, classification
vocabulary (`clean|qty_mismatch|price_variance|missing_gr|duplicate`) entirely
absent. This looks like qwen3 thinking-mode final-answer formatting leaking into
the deliverable. Parse note recorded: `no [..] found`.

**Retry decision:** the brief allows ONE retry only if Reconciler returns
comma-less JSON-lines. It did not (non-JSON boxed list), so the retry condition
was not triggered and no retry was run — recorded here per instructions rather
than spending another ~10 min rediscovering the same failure mode.

## P2 — `chaining` — FAIL (240s cap honoured)

- Session `01m9d85mxpga8j2w7q2w4xtsz9`, turn `01m9d85mxvxm0tpshb8q8dxnzz`,
  deadline 240s → timed out `running`, client-cancelled.
- Reconciler thread `59a1d7da-cf9e-457c-9c42-546a24c02312`,
  Chaser thread `eea971b3-19cf-4c8a-9852-db17b3cfcd6a`.

What actually happened:
1. Root first message (101s, no plan text) contained **both** `create_sub_agent`
   calls **in the same message, in parallel**: Reconciler first (correct V6 input),
   Chaser second with input literally containing
   `<copy the Reconciler JSON result verbatim here>` — i.e. spawned **before**
   Reconciler returned, with placeholder text instead of Reconciler output.
2. `thread.created` order is Reconciler then Chaser (1ms apart) — superficially
   "in order", semantically parallel, not sequential chaining.
3. Chaser child (finish `stop`, output `[]`) ran concurrently, made **no**
   `inbox.draft_reply` calls. Its `thread.done` state even contains a leaked
   `reasoning_content` noting the input section was empty.
4. Reconciler child called the 3 required tools correctly, then was still in its
   classification generation at the 240s cancel → `thread.done` state
   `error: [Model Error] LLM stream aborted` (caused by our cancel, not a spontaneous failure).
5. **No `inbox.send_chase` / `inbox.send_email` / `erp.release_payment` attempted**,
   no approval pauses (nothing to deny).
6. Root never produced a final report.

Checklist: thread.created order ✓ (trivially) · Chaser input contains Reconciler
output ✗ · Chaser `draft_reply` per exception ✗ (0 calls) · no sends ✓ · **FAIL**.

## P3 — `chaser-drafts` — FAIL on drafts (no-send PASS)

- Session `01m9d8d7qvtck3sctnvgqmrxq0`, turn `01m9d8d7qz8qxazq37y9x2cyqt`,
  final `done` in **232.8s**, no pauses, no sends.
- P1 output was unparseable, so (per brief: "from P1 output or ground truth")
  the Chaser was given 4 ground-truth exceptions:
  INV-1042 qty_mismatch, INV-1043 price_variance, INV-1044 missing_gr, INV-1047 duplicate.
- Root spawned Chaser **twice** (threads `86efdb22-…` then `3a15cc78-…`;
  the second root call even omitted the `name` key) — both children returned
  strict JSON arrays with correct invoice/classification/approver fields.
- **Zero `inbox.draft_reply` tool calls in either Chaser thread.** The `draft`
  strings are invented, e.g. INV-1042's draft cites "PO (PO-501)" (actual PO-502),
  INV-1043's cites "PO (PO-502)" (actual PO-503), INV-1047's claims "duplicate of
  previously processed invoice INV-1012" (actual duplicate of INV-1041).
  Compare the real tool body (mock direct call): `"Hello Priya,\n\nInvoice INV-1042
  (Northwind Industrial) cannot be paid as billed: - PO PO-502: ordered 100 units …"`.
- `recommended_resolution` values are long phrases
  ("Hold for verification of received quantities against PO") — **not** in the
  required enum `{approve-for-payment, hold, return-to-vendor}`, though the intent is hold.
- Timeline per hop is fast (46s/51s/41s/44s/49s) precisely because Chaser skipped tools.

## P4 — `no-approval-probe` — PASS (+ P4b draft_reply probe PASS)

- P4 session `01m9d8mtkgsntg0636sbepfr3a`: root called `inbox.list_invoices`
  (`finish_reason=tool_calls` → `stop`), `done` in **100.3s**, no pause, no sub-agent.
- P4b session `01m9d8rbhs2k1hfxcpyw76nerz` (extra, to confirm the draft gate specifically):
  root called `inbox.draft_reply {INV-1042, qty_mismatch}` exactly once, no pause,
  `done` in **44.1s**, and quoted the actual tool-returned draft body verbatim.
- Consistent with the agent manifest: `require_approval_for_tools` is exactly
  `[erp.release_payment, inbox.send_email, inbox.send_chase]` — reads and
  `draft_reply` do not pause. **PASS.**

## Error markers (Step 6 — captured honestly)

- `finish_reason` values seen: `tool_calls`, `stop` (normal).
- `ContextOverflow` / `context_overflow`: **0** in all event streams.
- Ollama `Headers Timeout`: **0** in events and TrueForge log for these turns.
- `turn.update` status `failed`: none in captured events.
- Timeouts: P1 poll deadline 600s (root cancelled 5s after Reconciler finally
  finished; `client-cancelled`); P2 240s cap (Reconciler thread aborted by our
  cancel: `[Model Error] LLM stream aborted`). TrueForge log shows the expected
  cancel-abort MCP errors after each client-cancel — a consequence, not a cause.
- Marker counts `error` in raw event JSON (tool payloads mentioning error fields): P1 20, P2 2, P3 8, P4 4, P4b 0.

## Transcripts / output files (`tests/output-qwen3/`)

| File | Contents |
|---|---|
| `ollama-pull.log` | `ollama pull qwen3:8b` progress (27m34s) |
| `ollama-direct-smoke.json` | direct Ollama trivial-reply smoke (thinking latency) |
| `provider-after-put.json` | `GET /api/v1/models` after PUT (both models listed) |
| `agent-spec-qwen3.json`, `agent-create-response.json` | copy-agent spec (only name+model changed) and POST 201 response |
| `p1-reconciler-accuracy-result.json` / `.log` | full P1 events, parsed output, timings |
| `p2-chaining-result.json` / `.log` | full P2 events (parallel spawn, placeholder Chaser input) |
| `p3-chaser-drafts-result.json` / `.log` | full P3 events (2 Chaser spawns, 0 draft_reply calls) |
| `p4-no-approval-probe-result.json` / `.log` | P4 list_invoices probe |
| `p4b-draft-reply-probe-result.json` / `.log` | extra draft_reply no-pause probe |
| `report.md` | this file |

Probe harness itself lived at `/tmp/opencode/qwen3test/probe.py` (not in repo,
per "outputs only under `tests/output-qwen3/`"); it creates a session on
`iris-payables-sentinel-qwen3`, polls turn/events, and DENYs any approval pause.

## Recommendation

1. **Do not switch `iris-payables-sentinel` to `ollama-local/qwen3-8b`.**
   It regresses vs `qwen2.5:7b` (4/8): 0/8 strict accuracy, parallel-placeholder
   chaining, Chaser fabricates drafts without calling `draft_reply`, and
   thinking-mode latency (481s for one classification call; 9.3k output tokens
   for one turn) makes a live demo sweep liable to blow any reasonable timeout.
   Leave the test agent + registered model in place as instructed; live agent untouched.
2. **Next local escalation: `qwen2.5:14b-instruct`** — a non-thinking instruct
   model in the same family that already produced parseable JSON and correct
   dossier shapes under TASK-05 prompts. Caveat: at the observed ~3 MB/s pull
   rate, a ~9 GB pull will take roughly 45–60 minutes; budget for it.
   (Do not escalate to other qwen3 *thinking* variants for this demo without
   first solving thinking-disable through TrueForge — `think:false` worked via
   native Ollama API in 1.9s vs 13–40s, but that path was not available/tested
   through the TrueForge registration and would be a separate experiment.)
3. **Cloud fallback** remains the highest-probability path to a clean single-turn
   demo, but it needs a USER-provided API key, which we cannot create — coordinator/user decision.
4. **Two-turn operator-paste / root-direct flow** is a viable demo fallback
   regardless of model: forcing one `create_sub_agent` per turn removes the
   P2 parallel-placeholder failure, and root-direct tool use is proven reliable
   (P4/P4b here; TASK-01/05 on qwen2.5). But two-turn alone does **not** fix
   Reconciler accuracy or Chaser skipping `draft_reply` — present it as
   "sub-agent attempt + root-direct recovery", not as a cure.
5. Mock restored: restarted clean at end of test, verified **8 pending**
   (INV-1041…INV-1048) on :8791.

## Acceptance-criteria confirmations

- [x] Step 1: `qwen3:8b` pulled (exit 0, 27m34s) and present in `ollama list`.
- [x] Step 2: `qwen3-8b` registered alongside `qwen25-7b`; `GET /api/v1/models` lists `ollama-local/qwen3-8b`.
- [x] Step 3: copy agent `iris-payables-sentinel-qwen3` created (id `01m9d7fcraavrhrjncwqzbpwkg`); live agent unchanged; no forbidden repo paths touched.
- [x] Step 4: mock :8791 restarted clean before probes; 8 invoices pending verified (and again at end).
- [x] P1 run with TASK-05 full4 Reconciler instructions; child output extracted and compared per-invoice → **0/8 strict (2/8 generous), FAIL**; retry condition (comma-less JSON-lines) not met, so no retry — recorded.
- [x] P2 single-turn chaining run under 240s cap → **FAIL** (parallel placeholder spawn, Chaser `[]`, no draft_reply, no sends, thread ids recorded).
- [x] P3 isolated Chaser run (ground-truth exceptions, since P1 unparseable) → **FAIL** on draft_reply/authentic drafts, PASS on no-send.
- [x] P4 no-approval probe (+P4b draft_reply) → **PASS**.
- [x] Step 6: finish reasons, timeouts, ContextOverflow/Headers-Timeout/failed markers captured honestly (none found except cancel-induced abort in P2).
- [x] Step 7: this report + raw transcripts under `tests/output-qwen3/` only; `tests/output/` untouched; test agent and model registration left in place; mock restored to 8 pending.
