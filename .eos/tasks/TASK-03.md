---
id: TASK-03
title: Agent spec: tool registration, literal-name approval gates, sub-agents enabled
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-01, TASK-02]
---

# TASK-03 — agent-spec-approval-gates

## Description
Single agent spec driving the demo: registers mock MCP servers by URL, gates exactly the three irreversible actions by LITERAL tool name, enables dynamic sub-agents. Caveat to carry into the deck: `@write`/`@destructive` only match tools an MCP server has *labeled* — unlabeled tools run UNAPPROVED — hence literal names (plan §2.3, research Tool-Approval caveat).

## Requirements
- `agents/iris-sentinel.json` with `mcp_servers[]` entries pointing at `http://localhost:8791/mcp` (URL transport, no stdio).
- `require_approval_for_tools: ["erp.release_payment", "inbox.send_email", "inbox.send_chase"]` — literal names ONLY; no `@write`, no `@destructive`, no `@all`.
- Reads (`list_*`, `get_*`) and `draft_*` ungated — "gate the actions you can't undo, and only those."
- `config.dynamic_sub_agents.enabled: true`; compaction left default-on (80%).
- Model: `custom` provider `http://localhost:11434/v1` per TASK-01 decision.
- User (guide) involvement: during the manual chat probe the user clicks Allow AND Deny in the chat UI (physical clicks only a human can make) and confirms both states behave as scripted.

## Expected output
`agents/iris-sentinel.json`; `docs/agent-spec-notes.md` (gate rationale + unlabeled-tools caveat)

## Acceptance criteria
- [x] Spec parses as valid JSON (`agent/iris-payables-sentinel.json` — caller-instructed path/name superseding the manifest's `agents/iris-sentinel.json`; see Status)
- [x] Gated list is exactly the 3 literal tool names; zero `@`-prefixed entries
- [x] MCP servers registered by HTTP URL only (single combined `iris-mock` → `http://localhost:8791/mcp`, dotted raw names; see Status)
- [x] Approval pause with working Allow AND Deny; read + draft tools run with NO pause — verified via API probe (`POST /turns/{id}/events` `user.tool_approval`, the same resume endpoint the chat UI uses); human physical click-through in the chat UI was NOT performed by the agent and remains a guide step (see Status)

## Verification method
(to-be-run checks — corrected 2026-12-09 to the live OpenAPI shape: file is `agent/iris-payables-sentinel.json`, a `CreateAgentRequest` with the spec nested under `manifest`; agent get/update take the immutable agent **id**, not the name)
```
python3 -c "import json;s=json.load(open('agent/iris-payables-sentinel.json'));g=s['manifest']['mcp_servers'][0]['require_approval_for_tools'];assert set(g)=={'erp.release_payment','inbox.send_email','inbox.send_chase'} and not any(t.startswith('@') for t in g) and s['manifest']['mcp_servers'][0]['preload'] is True and s['manifest']['config']['dynamic_sub_agents']['enabled'] is True"   # exit 0
grep -n "stdio" agent/iris-payables-sentinel.json agent/create-agent.sh   # expect no matches (exit 1)
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8790/   # 200, then probe turns: erp.release_payment → tool.approval_required pause, answer allow (payment state changes) and deny (no change); read/draft turns complete with no pause
curl -s http://localhost:8790/api/v1/mcp-servers/iris-mock/tools | python3 -c "import sys,json;names={t['name'] for t in json.load(sys.stdin)['data']};assert names=={'erp.get_purchase_order','erp.get_ledger_dump','erp.release_payment','erp.update_invoice_status','inbox.list_invoices','inbox.list_threads','inbox.draft_reply','inbox.send_email','inbox.send_chase','sheet.get_goods_receipts'};print('10 dotted names PASS')"   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done (API-verified) — 2026-12-09 ~15:26 IST. Agent registered live in TrueForge on :8790 as `iris-payables-sentinel` (server id `01m9d3m5hydrpttcqgr2rnqgf3`, `POST /api/v1/agents` → 201), model pinned `ollama-local/qwen25-7b`, combined MCP connector `iris-mock` → `http://localhost:8791/mcp` (201, `auth_status: not_required`). TrueForge itself was not restarted. Spec artifact: `agent/iris-payables-sentinel.json` (full CreateAgentRequest) + `agent/create-agent.sh` (idempotent register/create-or-PUT-by-id; rerun verified exit 0 — MCP 409 duplicate tolerated, agent POST 409 → PUT by id 200). The manifest's expected `docs/agent-spec-notes.md` was NOT created (caller scope fence: `docs/` owned by others); gate rationale is recorded here instead.

Layout decision: combined `/mcp` mount (single `iris-mock` server), NOT the 3 per-server bare mounts — raw `tools/list` names are the dotted `erp.*`/`inbox.*`/`sheet.*` names, so the plan §2.3 literal approval names match exactly (TASK-02 finding: literals match raw names). `GET /api/v1/mcp-servers/iris-mock/tools` verified == the 10 expected dotted names. `enable_tools` lists those 10 literals explicitly (not `@all`); `preload: true` set (TASK-01: deferred discovery fails on qwen2.5:7b — missing tool arguments in the `call_tool` meta-call); `config.dynamic_sub_agents.enabled: true` explicit (schema default true); compaction explicitly enabled (default-on 80%).

Gate rationale / unlabeled-tools caveat (for deck): server default `require_approval_for_tools: ["@write","@destructive"]` was REPLACED by the explicit 3-literal list. `@write`/`@destructive` only match tools an MCP server has labeled with those hints — unlabeled tools would run UNAPPROVED — hence literal raw names. `@all` would pause every tool including reads/drafts; kept minimal instead: reads (`list_*`/`get_*`) and `inbox.draft_reply` ungated. Note: `erp.update_invoice_status` (a reversible mock status write) is enabled but intentionally NOT gated, per the exactly-3-literal requirement — flag for caller if that judgement is disputed.

Verification runs (actual outputs, 2026-12-09; driver in /tmp, sessions on the NAMED agent):
- Full sweep attempt first: turn prompt with 5 sequenced steps (`Sweep…` style) — qwen2.5:7b called `inbox.list_invoices` (no pause ✓) then stopped with an overview after step 1, never reaching release (session `01m9d3n28hjzv6ewmh8efp0tdx`, turn `01m9d3n299876v9vd2ddp12ax6`, state done). Per caller fallback, direct single-action probes were used:
- ALLOW probe PASS: prompt MUST call `erp.release_payment ["INV-1041"]` → `tool.approval_required` pause (thread `main`, tool_call `call_xroa6xy6`, turn state paused) with mock INV-1041 still `pending` → `POST …/turns/{id}/events` `user.tool_approval {status:"allow"}` → HTTP 201 → `tool.response released_mock … total 1200` → turn done, mock INV-1041 = `paid_released_mock` (session `01m9d3q6swdpvzbxzt5e1cbdgs`, turn `01m9d3q6t90c2tyep561pgnpbr`).
- DENY probe PASS: same probe on INV-1045 → pause (tool_call `call_fgkht9v7`) → `{status:"deny"}` → HTTP 201 → `tool.response` denial error, turn done, mock INV-1045 still `pending` (session `01m9d3qn0p93m36vs87g7tydx5`, turn `01m9d3qn13kv1desqphnzk7hcb`).
- UNGATED draft PASS: `inbox.draft_reply INV-1042 qty_mismatch` → done, 0 pauses, draft `MOCK-DRAFT-1` to Priya Nair `draft_not_sent` (session `01m9d3qyswhvqstj88jk1w1dg9`).
- UNGATED read PASS: `erp.get_purchase_order PO-501` → done, 0 pauses, "Acme Office Supplies Ltd", $1200 (session `01m9d3rm65jwpxm04ed5z462nb`).
- File checks: gated/preload/sub-agents python assert PASS (exit 0); `grep stdio` no matches (exit 1); `curl :8790/` → 200; tools/list assert PASS.

Unresolved / follow-ups (honest):
1. Human physical Allow/Deny click-through in the chat UI NOT done by agent (API equivalent above used the same resume endpoint) — guide step at demo rehearsal.
2. Full multi-step sweep in one prompt does not yet complete on qwen2.5:7b (stopped after step 1) — TASK-05/06 decomposition/instructions must strengthen this; single-action tool fidelity + gating are proven.
3. Mock side effect left in place: INV-1041 is `paid_released_mock` in the running mock's in-memory state (allow probe). Restart `node mock-mcp/server.js` to reset all invoices to `pending` before rehearsal. All other invoices remain `pending` (INV-1045 pending is the deny evidence).
4. `docs/agent-spec-notes.md` expected output not created (scope fence) — rationale lives in this Status section.
