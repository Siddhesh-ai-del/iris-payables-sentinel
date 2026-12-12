# AP Exception Sweep Report — run 3

- Run started (first event): 2026-12-12T14:32:52.264Z
- Model: openrouter/nemotron-3-ultra-free
- Duration: 51.6s (first→last event)
- Session / turn: 01m9naqfpje20c651345h5tp2e / 01m9naqfpje20c651345h5tp2e
- Source events: cloud-allow-evidence.json (12 events captured)

## How to read this in <2 minutes

- **Released:** none — no approved `erp.release_payment` in this run (no payment released).
- **Blocked / held:** no denied gated calls and no held exceptions captured.
- **Chased:** no chase sends and no drafts captured in this run.

## Exception table

Classification source: [not captured].

| Invoice | PO | Classification | Evidence | Status |
|---|---|---|---|---|
| INV-1041 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1042 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1043 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1044 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1045 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1046 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1047 | [not captured] | [not captured] | [not captured] | [not captured] |
| INV-1048 | [not captured] | [not captured] | [not captured] | [not captured] |

Counts captured: 8 invoice(s), 0 clean, 0 exception(s).

## Evidence pointers

- [not captured] — no Reconciler exception list was captured in the source events.

## Actions taken

- ✅ allowed gated call: `[not captured] ` at 2026-12-12T14:33:19.333Z (decision: allow).
- Tool calls captured: 2 total (erp.get_purchase_order ×1, erp.release_payment ×1).

## Actions blocked

- Approval-denied gated calls: none captured.

## Approval audit trail

| Timestamp | Tool | Args | Decision |
|---|---|---|---|
| 2026-12-12T14:33:19.333Z | [not captured] | [not captured] | allow |

Every captured `tool.approval_required` event is listed above (1 row(s)); decision from the correlated `user.tool_approval` event, or [not captured] when absent.

## Failure & recovery

- no injected failure in this run: no `[INJECT]` markers, tool errors, retries, or fallback were captured in the source events/final text.

## Root final text (verbatim)

Source: turn.done output in events. Reproduced verbatim below:

Payment released for INV-1041 (PO-501, $1,200) — mock batch MOCK-BATCH-1.

## Run metadata (source)

- Events: 12; tool calls: 2; gated audit rows: 1.
- Classifications source: [not captured]; Chaser source: [not captured]; final-text source: turn.done output in events.
- Token usage (summed from model.message events): input 13365, output 239.

