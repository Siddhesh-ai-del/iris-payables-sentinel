# mock-mcp — mock MCP-over-HTTP servers + synthetic fixtures (TASK-02)

Mock data sources for the **IRIS Payables Sentinel** TrueForge demo: a mock ERP, a mock AP
inbox, and a goods-receipt sheet, speaking **MCP over HTTP** (Streamable HTTP primary,
legacy SSE fallback) on `http://localhost:8791`. Zero dependencies — Node ≥ 18 stdlib only,
**no `npm install` needed**. All data is synthetic; gated tools mutate in-memory state only.

## Start (one command)

```bash
node mock-mcp/server.js        # or: bash mock-mcp/start.sh  ·  npm --prefix mock-mcp start
# mock-mcp listening on http://localhost:8791/mcp
```

Optional env: `PORT` (default 8791), `HOST` (default 127.0.0.1).

## Endpoints & tool names (verified against TrueForge 0.188.0 source, 2026-12-09)

TrueForge probes transports in order `["streamable-http", "sse"]` using the official MCP SDK
clients (`trueforge-core/dist/core/mcp/remoteMcpClient.js`), so **Streamable HTTP is primary**
here; legacy SSE (`GET /sse...` + `POST /messages`) is kept as fallback.

Tool-name findings from `trueforge-core` (`toolSelectors.js`, `toolNames.js`,
`convertMCPServers.js`): agent-spec literals (`enable_tools`, `require_approval_for_tools`)
match the **raw** `tools/list` name by exact equality, while the LLM-facing name is sanitized
(`.` → `_`) and gets **no server prefix**. This process therefore serves both registration styles:

| Registration | URL | Tool names on the wire | LLM-facing | Approval literal |
|---|---|---|---|---|
| **3 servers (recommended)** | `/mcp/erp`, `/mcp/inbox`, `/mcp/sheet` | bare: `release_payment`, `send_email`, … | bare | per-server bare: erp `["release_payment"]`, inbox `["send_email","send_chase"]` |
| Combined (manifest curl) | `/mcp` | dotted: `erp.release_payment`, `inbox.send_email`, … | `erp_release_payment`, … | dotted |

Write tools also carry `readOnlyHint: false`, so `@write` gating works as a backstop — but the
plan (§2.3) gates by **literal name**; do that.

### Tools

| Canonical | Server | Read-only | Gated (plan §2.3) | Purpose |
|---|---|---|---|---|
| `erp.get_purchase_order` | erp | ✓ | | PO by `po_id` (or all/by vendor) |
| `erp.get_ledger_dump` | erp | ✓ | | ~520-row ledger (context-engineering moment; `limit`/`offset` optional) |
| `erp.release_payment` | erp | | ✓ **gated** | Mock-release pending invoices (in-memory) |
| `erp.update_invoice_status` | erp | | | Hold / return-to-vendor etc. (in-memory) |
| `inbox.list_invoices` | inbox | ✓ | | The 8-invoice synthetic batch + source emails |
| `inbox.list_threads` | inbox | ✓ | | Prior chase threads (`exception_type`/`status` filters) |
| `inbox.draft_reply` | inbox | ✓ | | Draft a chase reply; resolves approver from the directory. Never sends |
| `inbox.send_email` | inbox | | ✓ **gated** | Mock-send email (in-memory log only) |
| `inbox.send_chase` | inbox | | ✓ **gated** | Chase directory approver for an exception type |
| `sheet.get_goods_receipts` | sheet | ✓ | | Goods-receipt CSV rows (optional `po_id` filter) |

Calls accept either the dotted or bare form on any mount (lenient resolution), e.g.
`tools/call {name:"erp.get_purchase_order"}` on `/mcp/erp` also works.

## Register in TrueForge (connector schema, from live `GET /api/v1/openapi.json`)

```bash
# 3-server registration (recommended)
curl -X POST http://localhost:8790/api/v1/settings/mcp-servers -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"remote","name":"erp","url":"http://localhost:8791/mcp/erp","description":"Mock ERP (synthetic AP fixtures)"}}'
curl -X POST http://localhost:8790/api/v1/settings/mcp-servers -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"remote","name":"inbox","url":"http://localhost:8791/mcp/inbox","description":"Mock AP inbox (synthetic)"}}'
curl -X POST http://localhost:8790/api/v1/settings/mcp-servers -H 'Content-Type: application/json' \
  -d '{"manifest":{"type":"remote","name":"sheet","url":"http://localhost:8791/mcp/sheet","description":"Mock goods-receipt sheet (synthetic CSV)"}}'
# Verify TrueForge can list tools through the connector:
curl http://localhost:8790/api/v1/mcp-servers/erp/tools
```

No `auth` field → no credentials (matches catalog keyless servers). Agent spec then attaches
`{name:"erp", require_approval_for_tools:["release_payment"]}` etc. (TASK-03's step.)

## Fixtures (`../fixtures/`, all synthetic, committed)

| File | Contents |
|---|---|
| `erp/invoices.json` | 8 invoices INV-1041…1048 (bare array) |
| `erp/purchase_orders.json` | 6 POs PO-501…506 (bare array) |
| `erp/ledger.json` | 520 historical ledger rows (bare array, deliberately large) |
| `inbox/invoice_emails.json` | 8 invoice emails, one per invoice, referencing invoice + PO ids |
| `inbox/approver_directory.json` | exception_type → approver (qty_mismatch→Priya Nair; price_variance→Daniel Osei; missing_gr→Marta Kowalski; duplicate→Sarah Linden) + vendor billing contacts |
| `inbox/chase_threads.json` | 3 prior chase threads (resolved / awaiting / under-review) |
| `gr/goods_receipts.csv` | 5 GR rows; **PO-504 deliberately has none** |
| `expected/exceptions.json` | Ground truth per invoice: clean×2, qty_mismatch×2, price_variance×1, missing_gr×2, duplicate×1, with evidence + expected approver |

Consistency rules baked in: every `amount_invoiced = qty × unit_price`; invoice vendor matches
PO vendor; clean invoices match PO qty/price and a full GR; each exception invoice has exactly
**one** defect (qty short vs GR, price ≠ PO, no GR row, or exact re-billing of INV-1041 as
INV-1047 incl. same GR-9001). Ledger rows are historical (INV-7xx/8xx/9xx) — none of the 8
pending invoices appears as paid.

## Verify

```bash
node mock-mcp/server.js &
node mock-mcp/probe.js   # initialize + tools/list on all 4 mounts + a tools/call → ALL PROBES PASSED
curl -s -X POST http://localhost:8791/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | grep -q "release_payment"   # exit 0
python3 -c "import json;i=json.load(open('fixtures/erp/invoices.json'));p=json.load(open('fixtures/erp/purchase_orders.json'));l=json.load(open('fixtures/erp/ledger.json'));e=json.load(open('fixtures/expected/exceptions.json'));assert len(i)==8 and len(p)==6 and len(l)>=500 and len(e)>=8"
test -s fixtures/gr/goods_receipts.csv
```

## Notes / limits

- Stateless-friendly: `initialize` issues an `mcp-session-id`; the server does not reject
  unknown/absent sessions (mock robustness for curl probes and reconnects). `DELETE` drops a session.
- `GET` on a Streamable-HTTP mount returns 405 (spec-compliant: no server-initiated stream offered).
- State (`paid_released_mock`, sent/draft/chase logs) is in-memory and resets on restart.
- Restart = fixture reset. There is intentionally **no** reset endpoint and no write to disk.
