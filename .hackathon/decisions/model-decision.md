# Model decision — TASK-01 (tool-calling validation)

```yaml
model: "qwen2.5:7b (Ollama, Q4_K_M) via TrueForge custom provider ollama-local/qwen25-7b"
provider_base_url: "http://localhost:11434/v1 (keyless, auth omitted)"
decision: "LOCAL PASS — keep qwen2.5:7b; do NOT switch to cloud fallback; do NOT pull other candidates yet"
condition: "Agent spec MUST preload MCP tool schemas (preload: true / preload_tools). Deferred-discovery mode FAILED with this model (evidence §4)."
date: "2026-12-09 ~15:17-15:19 IST (before the Dec 10 12:00 IST gate)"
status: "awaiting user (guide) approval at M1 checkpoint"
```

## Why this model

`qwen2.5:7b` is already pulled, reports `capabilities: ["completion","tools"]` in
Ollama `/api/tags`, and passed every tool-calling probe that matters for M1 on the
first attempt — directly against Ollama (§1), end-to-end through TrueForge against
TASK-02's real mock MCP (§3), and against a throwaway probe MCP (§3b). The one failure
mode found is a TrueForge harness mode (deferred tool discovery, §4), not raw model
tool emission, and it has a config workaround (`preload`). Pulling `qwen3:8b` /
`qwen2.5:14b-instruct` now would burn time against the Dec 12 deadline to re-test a
path that already works; they remain the first escalation if TASK-03+ multi-step
fidelity degrades.

## Evidence (actual transcripts, 2026-12-09)

### §0 Stack verified live
- `GET http://localhost:8790/` → `200` (TrueForge pinned `0.188.0`, already running; not restarted).
- `GET http://localhost:11434/api/tags` → `qwen2.5:7b`, `context_length: 32768`,
  `capabilities: ["completion","tools"]`, `parameter_size: "7.6B"`, `Q4_K_M`.
- Provider registered keyless (auth omitted) → `201`; `GET /api/v1/models` →
  `ollama-local/qwen25-7b` (warning: "Reasoning effort is not configured for this
  model, which may affect TrueForge's performance." — noted, non-blocking here).

### §1 Direct Ollama tool-calling (OpenAI-compatible, no TrueForge): PASS first try
Request: `POST http://localhost:11434/v1/chat/completions`, tools=`[get_invoice_total(invoice_id)]`,
system "You must use the tool… Do not guess amounts", user "What is the total for invoice INV-1001? Use the tool."
Response (elapsed 1.4s, warm): `finish_reason: "tool_calls"`, well-formed call
`{"name":"get_invoice_total","arguments":"{\"invoice_id\":\"INV-1001\"}"}` (args parse as valid JSON).
Round 2 (tool result `{"invoice_id":"INV-1001","total":739201,"currency":"INR"}` fed back) →
`"The total for invoice INV-1001 is 739201 INR."` — derived from the tool result, not guessed
(739201 existed only in the tool payload).

### §2 TrueForge non-tool turn: PASS
Session `01m9d356archx68xg7w5wy4jk2`, turn `01m9d35nye51tps8mfbc7tpws2`
(`POST /sessions/{id}/turns`, `stream:false`, input `user.message`):
asked to reply with exactly `TF-OLLAMA-OK-42` → final `model.message` content was exactly
`TF-OLLAMA-OK-42`, `finish_reason: "stop"`, state `done` (~11s cold).

### §3 TrueForge + TASK-02 real mock MCP, tools preloaded: PASS (primary AC transcript)
At first probe (~15:17 IST) `http://localhost:8791/mcp` was down; on recheck (~15:18 IST)
TASK-02's `iris-mock-mcp` v0.1.0 was up (10 tools: `erp.*`, `inbox.*`, `sheet.*`, dotted names).
Registered it in TrueForge as `task01-iris-mock` (deleted again after the test), session
`01m9d395w6bw7vzsd7yxwd45my` with `preload: true`, `require_approval_for_tools: []`,
turn `01m9d395we0sqrj4516k24qakp`, user: "Use the erp.get_purchase_order tool with po_id PO-501.
What vendor_name and amount_ordered does purchase order PO-501 have?"
Ground truth (direct MCP call minutes earlier): PO-501 → `vendor_name "Acme Office Supplies Ltd"`, `amount_ordered 1200`.
Turn events, verbatim excerpts:
- `mcp.initialize` — server `task01-iris-mock`, `transport_type: "streamable-http"`.
- `model.message` `finish_reason: "tool_calls"`, function `erp_get_purchase_order` (dotted name sanitized),
  `tool_info: {"type":"mcp","name":"erp.get_purchase_order","server_id":"task01-iris-mock"}`,
  arguments `"{\"po_id\":\"PO-501\"}"` (valid JSON).
- `tool.response` content: `{"po_id":"PO-501","vendor_id":"V-01","vendor_name":"Acme Office Supplies Ltd",…,"amount_ordered":1200,…}`.
- Final `model.message`: **"Purchase order PO-501 is from vendor \"Acme Office Supplies Ltd\" with an amount ordered of $1200."** — matches ground truth exactly.
- `turn.done` state `done`, no required actions, ~4s. (Preloading all 10 mock tools cost
  968 tool-definition tokens — acceptable.)

### §3b Corroboration: throwaway probe MCP through TrueForge: PASS
Earlier (mock not yet up): a std-lib Python probe MCP on `localhost:8795` (`/tmp`, since
killed/de-registered; TASK-02 files untouched) with `get_invoice_total → {"total":739201,…}`.
Session `01m9d36x0481z4sx2hkp2n5st3`, turn `01m9d36x0e3d574jnp0pkbpak8`: `finish_reason:"tool_calls"`,
args `{"invoice_id":"INV-1001"}`, `tool.response` with total 739201, final
"The total for invoice INV-1001 is 739,201 INR." Same path as §3, independent server.

### §4 TrueForge + MCP, deferred discovery (no preload): FAIL — use preload
Session `01m9d379v3pecg981cyc8sxvag`, turn `01m9d379vavf5cxpv3kjwk23c6` (probe MCP, asked for `INV-1002`):
- Model emitted only the system meta-tool: `call_tool` with arguments
  `{"tool_name":"get_invoice_total","mcp_server":"task01-probe-mcp"}` — **missing the tool's own arguments**
  (no `invoice_id`), so the probe was called with `invoice_id: ""` and returned an error payload
  (probe bug noted: that payload was not flagged `isError`).
- Model then answered "The invoice INV-1002 was not found…" instead of retrying with the id.
⇒ **Decision condition:** TASK-03's agent spec must set `preload: true` (or explicit
`preload_tools`) for its MCP servers with this model. Deferred discovery is unusable
here; preloaded definitions (§3: 91 tokens for 1 tool, 968 for 10) cost nothing measurable.

## What was NOT validated (honest limits)
- **Exa MCP blocked server-side:** `POST /api/v1/settings/mcp-servers` for
  `https://mcp.exa.ai/mcp` → `400 {"error":{"message":"Outbound URL blocked for host \"mcp.exa.ai\""}}`
  because the running server was started with `OUTBOUND_URL_ALLOWED_HOSTS='["localhost"]'`.
  (Direct shell `initialize` to Exa returned HTTP 200 — Exa itself is reachable/keyless;
  only TrueForge's outbound allowlist blocks it.) I did not restart the coordinator's server;
  enabling Exa needs the server owner to restart with the allowlist extended. Non-blocking:
  localhost MCP (the demo's actual path, incl. TASK-02's mock) works.
- Single-tool, read-only calls only (§3/§3b). Gated-write behaviour (approval pause on
  `erp.release_payment` etc.), multi-tool ordering, sub-agents, and large-ledger context
  behaviour are TASK-03/05/09 validations, not proven here. The §4 deferred failure also
  means: do not rely on the model discovering tools mid-run.

## Fallback (NOT triggered)
Keep local. If TASK-03+ shows multi-step tool fidelity collapsing (repeated malformed
calls / wrong-arg calls even with preload), escalate in order: (1) pull `qwen3:8b`,
(2) `qwen2.5:14b-instruct`, re-run §3's exact probe; (3) only then the free-tier cloud
fallback from the plan (§2.6) — the user (guide) creates the free-tier account/key
(e.g. Google AI Studio) and supplies it **via environment variable only, never committed**;
models.md/provider specifics for that path are unverified against TrueForge today.

## Decision gate
Written 2026-12-09, before Dec 10 12:00 IST: **local path passes** → no fallback switch.

## Amendment 2026-12-09 — Cloud pivot

> Append-only amendment (user-approved, R08). The original decision above
> ("LOCAL PASS — keep qwen2.5:7b; do NOT switch to cloud fallback") is retained
> unchanged as the TASK-01 history; this section records the later pivot after
> cloud testing and supersedes it for the live demo agent only.

**Amended decision:** `openrouter/nemotron-3-ultra-free` (OpenRouter
`nvidia/nemotron-3-ultra-550b-a55b:free`, provider `openrouter` registered
server-side with `base_url https://openrouter.ai/api/v1`; key held only in the
TrueForge server config, redacted in API responses, never in this repo) is the
primary model for the live `iris-payables-sentinel` agent.
`ollama-local/qwen25-7b` is retained as the local fallback agent
(`iris-payables-sentinel-local-fallback`), and the earlier cloud test copy
`iris-payables-sentinel-cloud` is left untouched.

**Evidence** (from `/tmp/opencode/cloudtest/report.md`, 2026-12-09 cloud test;
all demo data synthetic):

- **Reconciler accuracy 8/8, twice.** P1 and P2 both produced strict-JSON
  Reconciler output matching `fixtures/expected/exceptions.json` on all 8
  invoices (classifications and evidence), vs the local baselines recorded for
  the same workload: `qwen2.5:7b` 4/8 and `qwen3:8b` 0/8 strict. The small
  local (7-8B) models available on this hardware did not reach the required
  multi-step/tool fidelity; the cloud model did.
- **Chaining PARTIAL → conditions.** P2 proved sequential (not parallel)
  Reconciler→Chaser chaining with the real Reconciler JSON (3093 chars) passed
  to Chaser, 6/6 `inbox.draft_reply` calls with correct approvers, and zero
  ungated sends/releases. Overall P1/P2 verdicts were PARTIAL only because of
  root-agent completion on the free tier within the test's 300s cap (see
  latency), not because of model reasoning.
- **Approval deny PASS.** P3: `erp.release_payment` paused for approval, a
  harness DENY returned "payment was denied — not executed", no
  `released_mock` anywhere, and INV-1041 remained `pending` in the mock.
  P4/P4b: ungated reads and `inbox.draft_reply` completed with no pause.
- **Latency.** Short turns 10-12s; root plan calls 41-48s; Reconciler
  generation 48s (P1) and 105s (P2, free-endpoint queueing); P2 children were
  done at ~261s but the root final report had not arrived within the 300s cap.
  P1 died 1.0s after Reconciler `thread.done` with a transient
  `[Model Error] Cannot connect to API:` / `ETIMEDOUT` to openrouter.ai; an
  immediate direct retry returned HTTP 200.
- **Rate limits.** No HTTP 429 observed anywhere in the cloud test (direct
  smoke x3 and TrueForge log); one transient `ETIMEDOUT`. Free-tier caps and
  queueing remain a real risk despite none binding in that test.

**Conditions for the cloud primary:**

- Allow a demo budget of at least 420s for a single-turn full sweep on the
  free tier (or use a two-turn flow presenting the completed sub-agent
  transcripts), plus a pre-demo smoke check / retry; if the free endpoint is
  unavailable, fall back to the local agent below rather than debugging live.
- Synthetic data only: prompts and tool results leave the machine to
  OpenRouter/upstream on the cloud path, which is acceptable only because all
  demo fixtures are synthetic. Never point this agent at real AP data.
- Key handling: the OpenRouter key is supplied via the
  `OPENROUTER_API_KEY` environment variable at registration time
  (`agent/register-openrouter.sh`), stored only in the TrueForge server-side
  provider config (redacted in responses), and never committed to this repo.
- **Updated escalation order: cloud (free nemotron, primary) → local
  (`ollama-local/qwen25-7b`, fallback agent) → cloud paid** if the free tier
  is unavailable or insufficient. The secondary registered model
  `openrouter/gemma-4-31b-free` (`google/gemma-4-31b-it:free`) was registered
  but deliberately not exercised in the cloud test, so it is `[UNVERIFIED]`
  as a drop-in and needs its own smoke run before being relied on.
