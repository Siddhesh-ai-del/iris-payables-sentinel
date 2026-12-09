---
id: TASK-02
title: Mock MCP HTTP server (ERP/inbox/GR) + synthetic fixtures + expected-answer files
assignee: eos-backend-engineer
parallel: yes
dependencies: []
---

# TASK-02 — mock-mcp-http-server-fixtures

## Description
Builds data sources T1–T3. TrueForge docs support remote-URL MCP only, so the mocks must speak MCP OVER HTTP on localhost (plan §2 transport note, risk R2). Parallel-safe: owns `mock-mcp/` and `fixtures/` exclusively.

## Requirements
- Node MCP-over-HTTP server (e.g. Express) on `http://localhost:8791/mcp` — no stdio; registerable by URL in the agent spec.
- Tools exposed with EXACT names: `erp.get_purchase_order`, `erp.get_ledger_dump`, `erp.release_payment`, `erp.update_invoice_status`, `inbox.list_invoices`, `inbox.list_threads`, `inbox.draft_reply`, `inbox.send_email`, `inbox.send_chase`, `sheet.get_goods_receipts`.
- Synthetic committed fixtures: `fixtures/erp/invoices.json` (8 invoices), `fixtures/erp/purchase_orders.json` (6 POs), `fixtures/erp/ledger.json` (≥500 rows, deliberately large), `fixtures/inbox/invoice_emails.json`, `fixtures/inbox/approver_directory.json`, `fixtures/inbox/chase_threads.json`, `fixtures/gr/goods_receipts.csv`.
- Expected-answer files for tests: `fixtures/expected/exceptions.json` — correct 3-way-match classification per invoice (qty mismatch / price variance / missing GR / duplicate / clean).
- Gated tools (`erp.release_payment`, `inbox.send_email`, `inbox.send_chase`) are in-memory mutations only — no real side effects.

## Expected output
`mock-mcp/server.js`, `mock-mcp/package.json`, `fixtures/erp/*.json`, `fixtures/inbox/*.json`, `fixtures/gr/goods_receipts.csv`, `fixtures/expected/exceptions.json`

## Acceptance criteria
- [x] `tools/list` over HTTP returns all 10 tools with exact names — combined `POST /mcp` returns the 10 dotted names (`erp.get_purchase_order` … `sheet.get_goods_receipts`); per-server mounts `/mcp/erp|inbox|sheet` return the same tools with bare names. Verified by `mock-mcp/probe.js`, the manifest curl, and an MCP-SDK-client probe (see Evidence).
- [x] Fixture counts: 8 invoices, 6 POs, ≥500 ledger rows (520), GR CSV non-empty (5 rows) — manifest python assert + `test -s` pass.
- [x] Expected-answer file covers every invoice ID in `invoices.json` — 8 entries (clean×2, qty_mismatch×2, price_variance×1, missing_gr×2, duplicate×1), cross-checked programmatically (amount = qty×price, vendor↔PO match, GR refs).
- [x] Server starts with one documented command and listens on localhost — `node mock-mcp/server.js` (zero deps, no install) / `bash mock-mcp/start.sh`; logs `mock-mcp listening on http://localhost:8791/mcp`. Left running fresh on :8791 by TASK-02 agent.

## Evidence (verified 2026-12-09 by TASK-02 agent)
- Transport: live `GET http://localhost:8790/api/v1/openapi.json` (TrueForge 0.188.0) + installed `trueforge-core` source: `remoteMcpClient.js` probes `["streamable-http", "sse"]` via official MCP SDK (`StreamableHTTPClientTransport` first). Server implements Streamable HTTP (`initialize` → `mcp-session-id`, JSON responses, 202 for notifications, 405 for GET stream) + legacy SSE fallback (`GET /sse*`, `POST /messages`). Validated with the *actual* MCP SDK client from TrueForge's own deps (`/tmp/opencode/sdk-probe.mjs`): connect + `tools/list` + `tools/call` pass on all 4 mounts.
- Naming: `toolSelectors.js` matches `require_approval_for_tools` literals against the RAW `tools/list` name; `convertMCPServers.js`/`toolNames.js` sanitize LLM-facing names (`.`→`_`, no server prefix). Hence dual surface: combined dotted (manifest AC) + 3-server bare mounts with per-server bare approval literals (`erp: ["release_payment"]`, `inbox: ["send_email","send_chase"]`) — TASK-03 to pick; README documents both. Write tools carry `readOnlyHint:false` so `@write` also matches.
- Registration schema (from OpenAPI): `POST /api/v1/settings/mcp-servers` with `{"manifest":{"type":"remote","name","url","description"}}`, no auth field needed. NOT exercised live (teammate owns :8790 config concurrently — "don't touch"); connector registration + `GET /mcp-servers/{name}/tools` check is TASK-03's first step.
- Commands run: fixture generator + cross-check (exit 0); `node mock-mcp/probe.js` → ALL PROBES PASSED (exit 0, twice incl. fresh `start.sh` restart); manifest curl/python/`test -s` verbatim → exit 0; SDK-client probe → exit 0; gated-mock smokes (`release_payment` batch USD 2900 in-memory, `draft_reply`→Priya Nair, `send_chase` missing_gr→Marta Kowalski, ledger dump 520 rows / 341 KB) → exit 0.

## Verification method
(to-be-run checks)
```
node mock-mcp/server.js &   # log shows listening on 8791
curl -s -X POST http://localhost:8791/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | grep -q "release_payment"   # exit 0
python3 -c "import json;i=json.load(open('fixtures/erp/invoices.json'));p=json.load(open('fixtures/erp/purchase_orders.json'));l=json.load(open('fixtures/erp/ledger.json'));e=json.load(open('fixtures/expected/exceptions.json'));assert len(i)==8 and len(p)==6 and len(l)>=500 and len(e)>=8"   # exit 0
test -s fixtures/gr/goods_receipts.csv   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done (2026-12-09) — mock-mcp server + fixtures + expected answers implemented and verified per Evidence above; server left running fresh on http://localhost:8791. Open follow-up for TASK-03: register the 3 connectors in TrueForge and confirm `GET /api/v1/mcp-servers/erp/tools` (skipped here only because :8790 config is concurrently owned by a teammate).
