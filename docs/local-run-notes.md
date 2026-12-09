# Local run notes — TrueForge pinned + Ollama (TASK-01, 2026-12-09)

Exact commands used/observed. Times IST (UTC+5:30). No keys anywhere: Ollama is keyless.

## 1. Stack (already running when TASK-01 started — do not start a second TrueForge on 8790)
- TrueForge: pinned `@truefoundry/trueforge@0.188.0` (never the floating latest tag), serving
  `http://localhost:8790` (`curl -s -o /dev/null -w "%{http_code}" http://localhost:8790/` → `200`).
  It was started by the coordinator with env `OUTBOUND_URL_ALLOWED_HOSTS='["localhost"]'`
  (this matters, see §5). I did not restart it. Standard pinned reproduction command:
  ```bash
  OUTBOUND_URL_ALLOWED_HOSTS='["localhost"]' npx --yes @truefoundry/trueforge@0.188.0 --port 8790
  ```
- Ollama daemon: `http://localhost:11434`, OpenAI-compatible base `http://localhost:11434/v1`.
  Model pulled by coordinator: `ollama pull qwen2.5:7b` (verified present:
  `curl -s http://localhost:11434/v1/models` and `/api/tags` → `capabilities: ["completion","tools"]`,
  `context_length: 32768`, `Q4_K_M`, 7.6B). No other models pulled (not needed, see decision doc).
- TASK-02 mock MCP: `iris-mock-mcp` v0.1.0 at `http://localhost:8791/mcp` (came up during TASK-01;
  `GET http://localhost:8791/` → status ok, 10 tools `erp.*`/`inbox.*`/`sheet.*`).

## 2. Register the model provider (keyless — omit `auth` entirely; schema: CustomModelProvider)
```bash
curl -s -X POST http://localhost:8790/api/v1/settings/model-providers \
  -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"custom","name":"ollama-local","base_url":"http://localhost:11434/v1","models":[{"model_id":"qwen2.5:7b","name":"qwen25-7b","properties":{"context_length":32768}}]}}'
# → HTTP 201 {"data":{"name":"ollama-local","manifest":{...,"type":"custom",...}}}
curl -s http://localhost:8790/api/v1/models
# → {"data":[{"name":"ollama-local/qwen25-7b","model_id":"qwen2.5:7b",...,
#     "warning":"Reasoning effort is not configured for this model..."}]}
```
Observed noise: TrueForge turn usage reports large `harness` input-token overhead (~1300 tokens);
first (cold) non-tool turn took ~11s, warm tool turns ~3-4s.

## 3. Chat over HTTP API (verified against live `/api/v1/openapi.json`; chat-UI equivalent)
Paths: `POST /api/v1/sessions` → `POST /api/v1/sessions/{session_id}/turns`
(`input: [{"type":"user.message","content":"…"}]`, `stream:false` returns running turn;
poll `GET …/turns/{turn_id}` / `GET …/turns/{turn_id}/events` until `state.status` is terminal).
Non-tool smoke (session `01m9d356archx68xg7w5wy4jk2`, turn `01m9d35nye51tps8mfbc7tpws2`):
prompt "Reply with exactly this token…: TF-OLLAMA-OK-42" → final content exactly `TF-OLLAMA-OK-42`.

## 4. MCP tool-call validation through TrueForge
### 4a. Real TASK-02 mock (primary evidence)
```bash
curl -s -X POST http://localhost:8790/api/v1/settings/mcp-servers -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"remote","name":"task01-iris-mock","url":"http://localhost:8791/mcp","description":"TASK-01 validation registration (removed after test)"}}'
# → 201 not_required.  GET /api/v1/mcp-servers/task01-iris-mock/tools → all 10 dotted tools listed.
# Session spec (INLINE) — preload is REQUIRED with qwen2.5:7b (see 4c):
# {"agent":{"spec":{"model":{"type":"fixed","name":"ollama-local/qwen25-7b"},
#   "instructions":"…MUST use the erp.get_purchase_order MCP tool; never guess…exact vendor_name and amount_ordered…",
#   "mcp_servers":[{"name":"task01-iris-mock","preload":true,"require_approval_for_tools":[]}]}}}
# Turn: "Use the erp.get_purchase_order tool with po_id PO-501. What vendor_name and amount_ordered…?"
```
Result (session `01m9d395w6bw7vzsd7yxwd45my`, turn `01m9d395we0sqrj4516k24qakp`): events
`mcp.initialize` (streamable-http) → `model.message` `finish_reason:"tool_calls"`, function
`erp_get_purchase_order` args `{"po_id":"PO-501"}` → `tool.response` `{…, "vendor_name":"Acme Office Supplies Ltd", …, "amount_ordered":1200, …}`
→ final "Purchase order PO-501 is from vendor \"Acme Office Supplies Ltd\" with an amount ordered of $1200."
— matches a direct (pre-turn) MCP ground-truth call. Full transcript in the decision doc §3.
Registration `task01-iris-mock` was deleted after the test; TASK-03 should register the mock itself.

### 4b. Corroboration: throwaway probe MCP (before the mock was up)
Std-lib Python streamable-HTTP MCP in `/tmp/opencode/task01/probemcp/server.py` on port 8795,
one tool `get_invoice_total` (`INV-1001 → total 739201 INR`), registered as `task01-probe-mcp`.
Same TrueForge→MCP→model shape, turn `01m9d36x0e3d574jnp0pkbpak8` → final
"The total for invoice INV-1001 is 739,201 INR." Probe killed + de-registered after the test;
nothing written to `mock-mcp/` or `fixtures/`. Direct-to-Ollama equivalent also passed (~1.4s).

### 4c. Deferred-discovery warning
Same probe setup WITHOUT `preload` failed — the model called the system `call_tool` meta-tool
without the tool's own arguments (`invoice_id` missing → empty id → error payload → model wrongly
answered "not found", no retry). Always ship TASK-03's spec with `preload: true` (or
`preload_tools`) for this model. Probe caveat: its not-found payload wasn't flagged `isError`;
the missing-argument root cause is unaffected.

## 5. Exa MCP: reachable from shell, blocked by TrueForge allowlist
Catalog (`GET /api/v1/catalogs/mcp-servers`) lists keyless `exa` → `https://mcp.exa.ai/mcp`;
direct `initialize` curl → HTTP 200. But registering it in TrueForge →
`400 Outbound URL blocked for host "mcp.exa.ai"` (server env above only allows `localhost`).
Fix (server owner's action, not done here): restart TrueForge with that env extended to
include `mcp.exa.ai`. The demo path (localhost mock MCP) is unaffected.

## 6. Cleanup state after TASK-01
- Provider `ollama-local` remains registered in TrueForge (intended; re-registering returns 409).
- Probe/mock test registrations (`task01-probe-mcp`, `task01-iris-mock`) deleted; probe process killed.
- TASK-02 mock server left running untouched. No sessions/agents files written to the repo.
