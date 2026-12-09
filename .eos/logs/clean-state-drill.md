# TASK-15 — Clean-state setup drill log (2026-12-09, IST)

**Verdict: PASS (with documented deviations).** A fresh `git clone` of the committed
repo brought up a working agent turn with ≥1 real MCP tool call and an approval
pause, using only README-documented steps (after the README fixes in §6), with
port substitutions and the local-fallback model path. Two README gaps were found
and fixed in the main repo; the fixed commands were re-run verbatim on a second
fresh instance (§6). The main dev-machine TrueForge (:8790) and mock (:8791) were
never killed or written to (evidence §7).

## 1. Documented deviations from "verbatim"

| # | Deviation | Why | Effect on claims |
|---|---|---|---|
| D1 | Clone TrueForge on port **8795** (not 8790), clone mock on **8796** (not 8791) | Main instance on :8790/:8791 holds valuable state and must not be killed. | Port override only; all URLs substituted consistently. README defaults unchanged. |
| D2 | Clone TrueForge started with `XDG_DATA_HOME=/tmp/opencode/clean-clone-tfdata` | First clone-TF start on :8795 without it was found to share the main instance's sqlite DB (`~/.local/share/trueforge/db/db.sqlite`) — same agents/providers visible. It was killed **before any write** (read-only GETs only) and restarted isolated; log then showed sqlite at `/tmp/opencode/clean-clone-tfdata/trueforge/db/db.sqlite` with empty agents/providers/models. | Prevents any overwrite of main state. On a fresh judge machine (single instance, empty default DB) this step is unnecessary; now noted in README env notes. |
| D3 | **Local fallback** model path (`ollama-local/qwen25-7b`) instead of cloud primary | OpenRouter free daily quota exhausted until ~05:30 IST; main repo `.env` deliberately NOT copied into the clone (gitignored; clone must be clean; local path is keyless). Cloud registration script was read-verified only, not re-run in this drill. | Drill proves the local-fallback path end-to-end; cloud-primary path remains as previously verified in TASKs 03/11 (not re-proven here). |
| D4 | Chat turn driven via HTTP API (`POST /api/v1/sessions` + turns) instead of browser chat (README step 9) | Headless drill; API path is the documented equivalent in `docs/local-run-notes.md` §3. Step 5 browser check replaced by `curl` HTTP 200 on `/`. | Browser navigation labels remain `[UNVERIFIED]` in README (unchanged, honest). |
| D5 | Direct gated-tool probe prompt instead of full "Sweep today's AP exceptions" trigger | TASK-15 instruction allows either; probe is deterministic and fast on `qwen2.5:7b`. | Proves ≥1 MCP call + approval pause + deny on the clone; full-sweep behaviour on local model not claimed by this drill. |
| D6 | Clone uses **committed HEAD** (`291554b`), not the main worktree's uncommitted state | Main worktree had pre-existing uncommitted/untracked files (`reports/latest.md` modified; several `.eos/tasks/TASK-*.md` untracked incl. TASK-15 itself). `README.md`, `agent/`, `fixtures/`, `mock-mcp/`, `scripts/` at HEAD were current. | Drill proves the committed/documented state a judge clones. |

## 2. Step-by-step commands + results (clone on :8795/:8796)

```bash
# --- 0. Clone (README step 1, local-path form) ---
rm -rf /tmp/opencode/clean-clone && git clone "/home/siddhesh/Projects/Code Relay 5.0" /tmp/opencode/clean-clone
# → exit 0 ("Cloning into '/tmp/opencode/clean-clone'... done.")
test -e /tmp/opencode/clean-clone/.env   # → absent (expected; .env is gitignored, nothing copied)
git -C /tmp/opencode/clean-clone status --porcelain   # → clean, exit 0
git -C /tmp/opencode/clean-clone log --oneline -3     # → 291554b feat(deck): TASK-07 … (TASK-13)
ss -ltnp | grep -E '8795|8796'          # → ports free

# --- 1. TrueForge pinned (README step 3, port 8795; allowlist as README step 2) ---
cd /tmp/opencode/clean-clone && OUTBOUND_URL_ALLOWED_HOSTS='["localhost","openrouter.ai"]' \
  nohup npx --yes @truefoundry/trueforge@0.188.0 --port 8795 > /tmp/opencode/clean-clone-trueforge.log 2>&1 &
# → attempt 1: HTTP 200 on http://localhost:8795/ ; log: "TrueForge v0.188.0 · standalone",
#   "Agent server listening on http://localhost:8795"
# ⚠ INCIDENT (D2): this start shared the main sqlite DB (agents on :8795 == main agents).
#   Killed listener pid 1343724, :8795 stopped, main :8790 still HTTP 200, main agents intact.
#   Restarted isolated:
cd /tmp/opencode/clean-clone && XDG_DATA_HOME=/tmp/opencode/clean-clone-tfdata \
  OUTBOUND_URL_ALLOWED_HOSTS='["localhost","openrouter.ai"]' \
  nohup npx --yes @truefoundry/trueforge@0.188.0 --port 8795 > /tmp/opencode/clean-clone-trueforge2.log 2>&1 &
# → HTTP 200 attempt 1; log: sqlite at /tmp/opencode/clean-clone-tfdata/trueforge/db/db.sqlite
curl -s http://localhost:8795/api/v1/agents                # → {"data":[],…}  (empty clone DB ✓)
curl -s http://localhost:8795/api/v1/settings/model-providers  # → {"data":[]}
curl -s http://localhost:8795/api/v1/models                # → {"data":[]}

# --- 2. Clone mock MCP (README step 4, PORT=8796) ---
cd /tmp/opencode/clean-clone && PORT=8796 nohup node mock-mcp/server.js > /tmp/opencode/clean-clone-mock.log 2>&1 &
# → "mock-mcp listening on http://localhost:8796/mcp … 8 invoices, 6 POs, 520 ledger rows, 5 GR rows"
curl -s -o /dev/null -w "%{http_code}" http://localhost:8796/   # → 200

# --- 3. Register keyless ollama-local provider (local-fallback path; payload per docs/local-run-notes §2) ---
curl -s -w "\nHTTP %{http_code}\n" -X POST http://localhost:8795/api/v1/settings/model-providers \
  -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"custom","name":"ollama-local","base_url":"http://localhost:11434/v1","models":[{"model_id":"qwen2.5:7b","name":"qwen25-7b","properties":{"context_length":32768}}]}}'
# → HTTP 201, curl exit 0
curl -s http://localhost:8795/api/v1/models
# → [{"name":"ollama-local/qwen25-7b","model_id":"qwen2.5:7b",…}]  (model already pulled in Ollama; not re-pulled)

# --- 4. Fallback agent spec (copy of checked-in spec; name+model changed) + register MCP + agent ---
python3 -c "<transform: name='iris-payables-sentinel-local-fallback', model='ollama-local/qwen25-7b' → /tmp/opencode/clean-clone-fallback-spec.json>"
curl -s -w "\nHTTP %{http_code}\n" -X POST http://localhost:8795/api/v1/settings/mcp-servers \
  -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"remote","name":"iris-mock","url":"http://localhost:8796/mcp","description":"Combined mock MCP (ERP/inbox/sheet, synthetic AP fixtures, dotted tool names)"}}'
# → HTTP 201 (auth_status not_required)
curl -s http://localhost:8795/api/v1/mcp-servers/iris-mock/tools
# → tool_count: 10, all dotted names erp.*/inbox.*/sheet.* ✓
curl -s -o /tmp/opencode/clone-agent-create.json -w "POST /api/v1/agents HTTP %{http_code}\n" \
  -X POST http://localhost:8795/api/v1/agents -H 'Content-Type: application/json' -d @/tmp/opencode/clean-clone-fallback-spec.json
# → HTTP 201; id 01m9ddsavxnx7dg347665pyzga, name iris-payables-sentinel-local-fallback,
#   model {type:fixed, name:ollama-local/qwen25-7b}

# --- 5. Fixtures reset (README step 8, verbatim) ---
cd /tmp/opencode/clean-clone && bash scripts/reset-fixtures.sh
# → "Fixtures restored to committed state." exit 0
```

Pre-state check (direct MCP call to clone mock): `inbox.list_invoices {status:"pending"}` →
INV-1041 present with `status:"pending"`, pending_count 8. Exit 0.

## 3. Probe run — ≥1 MCP call + approval pause + DENY (15 s)

Driver: `/tmp/opencode/probe_clone.py` (session → turn `stream:false` → poll →
on `paused`, POST deny via `POST /sessions/{id}/turns/{id}/events` → poll to terminal).
Prompt: *"Probe instruction: first call erp.get_purchase_order with po_id "PO-501"… Then call
erp.release_payment with invoice_ids ["INV-1041"] in the same turn…"*

```
POST /api/v1/sessions -> HTTP 201   session_id=01m9ddsq806qd3dbzs5ce2shk7
POST turn -> HTTP 200               turn_id=01m9ddsq87r6ev3q47gajtd7cs state=running
poll t+12s state=paused
  PAUSED: approval_required events=1
  DENY thread=main tool_call=call_f7dj9vlp -> HTTP 201
poll t+15s state=done
FINAL_OUTPUT: "The purchase order for \"PO-501\" is from \"Acme Office Supplies Ltd\".
               Payment release for invoice \"INV-1041\" was denied by the user."
probe_exit=0
```

Key events (full dump `/tmp/opencode/probe-events.json`):
- `model.message` tool_calls: `erp_get_purchase_order {po_id:"PO-501"}` + `erp_release_payment {invoice_ids:["INV-1041"]}` (model `ollama-local/qwen25-7b`).
- `tool.approval_required` thread=`main`, tool_call=`call_f7dj9vlp` (**approval pause observed**).
- `user.tool_approval` deny posted (HTTP 201), reason "TASK-15 clean-state drill: DENY, no payment (probe only)".
- `tool.response` for PO call: real fixture data (`vendor_name:"Acme Office Supplies Ltd"`, `amount_ordered:1200`) — **≥1 executed MCP tool call** ✓.
- `tool.response` for release call: `{"error":"User denied tool call: …"}` — gated tool **not executed**.
- Event sequence: `turn.created, mcp.initialize, model.message, tool.approval_required, turn.update, user.tool_approval, turn.update, tool.response, tool.response, model.message, turn.done`.

Post-state verification (direct MCP calls to clone mock):
- `inbox.list_invoices {status:"pending"}` → INV-1041 still `status:"pending"`, pending_count 8 ✓
- `inbox.list_invoices {status:"paid_released_mock"}` → count **0** ✓ (no payment released)

## 4. Teardown

Killed clone listeners only (:8795 pid 1344505, :8796 pid 1343990, :8797 pid 1346245 — see §6).
After: `:8790` pid 1252043 HTTP 200, `:8791` pid 1328045 HTTP 200; main agents unchanged
(`iris-payables-sentinel` 01m9d3m5…, `iris-payables-sentinel-local-fallback` 01m9date…, +2 others). Exit 0.

## 5. README gaps found

1. **Local fallback had no exact commands.** The subsection described the provider/agent in
   prose only ("a keyless `ollama-local` provider registered at …", "[UNVERIFIED] exact in-app
   copy steps"). A judge on a fresh machine could not execute it without inventing payloads
   (the exact provider payload existed only in `docs/local-run-notes.md` §2, unreferenced there).
2. **Second-instance DB sharing undocumented.** A second standalone TrueForge silently shares
   the default sqlite DB; on this dev machine that nearly turned the drill into a write against
   main state (caught read-only, pre-write). Irrelevant on a single-instance fresh machine, but
   a real trap worth one sentence.
3. **Step 1 placeholder wording.** `[PUBLIC-REPO-URL]` did not mention the local-path form that
   actually works pre-publication (this drill's clone method).

No wrong cloud-path commands were found by reading `agent/register-openrouter.sh` /
`agent/create-agent.sh` against the API; the cloud path itself was not re-run (quota, D3).

## 6. README fixes applied (main repo) + re-verification

Edits to `README.md` only (Quick-start numbering untouched, still 9 steps):
- Step 1: note local-filesystem-path substitution.
- Environment notes: second-instance sqlite sharing + `XDG_DATA_HOME` isolation sentence.
- Local-fallback subsection: replaced prose/`[UNVERIFIED]` with an exact, copy-pasteable
  command block (provider POST → models verify → MCP POST → spec transform → agent POST),
  using default ports 8790/8791 with an explicit substitute-ports note; marked API-verified.

**Re-run of the fixed block** (`:8797` fresh isolated TrueForge, `XDG_DATA_HOME=/tmp/opencode/clean-clone-tfdata2`,
same clone mock :8796; ports substituted 8790→8797, MCP url 8791→8796): provider HTTP 201,
`models: ['ollama-local/qwen25-7b']`, MCP HTTP 201, transform exit 0, agent HTTP 201
(`01m9ddv4h1kcyab98asw5am6rq`), agents list correct. All exits 0. The README block works verbatim
(modulo documented port substitution).

## 7. Acceptance-criteria mapping

- [x] Fresh clone + documented commands bring up a working turn with ≥1 MCP tool call
  (D1/D3/D4 deviations; local-fallback path; §2–§3 evidence).
- [x] Approval pause observed during the drill (§3: `tool.approval_required`, DENY HTTP 201, invoice unchanged).
- [x] Zero undocumented manual steps required — **after** the §6 fixes (before fixes: fallback
  registration + DB isolation were undocumented; both now documented and re-verified).
- [x] Drill log contains every command + its result (this file; outputs condensed where marked).
- [ ] User approved the (possibly fixed) README — **outstanding** (user/guide review of this log + README diff).
