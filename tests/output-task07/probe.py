#!/usr/bin/env python3
"""TASK-07 live combined probe on iris-payables-sentinel (cloud nemotron).
Usage: python3 probe.py [timeout_s] [label]
Single turn: plan + Reconciler (per-invoice PO calls; ERP timeout injected
on first call per po_id -> retry once -> sheet fallback noted in evidence)
-> Chaser (root copies real Reconciler JSON; drafts only) -> root presents
INV-1041 evidence then calls erp.release_payment for INV-1041 ONLY ->
probe ALLOWs that pause (DENYs any send_email/send_chase pause) -> short
final report incl. Failures & recoveries + Approval audit sections.
Saves /tmp/opencode/task07/<label>-result.json + <label>.log transcript.
Mock :8791 must already be running with MOCK_FAIL=erp_timeout.
"""

import json, re, sys, time, urllib.request, urllib.error, pathlib

TF = "http://localhost:8790"
OUT = pathlib.Path("/tmp/opencode/task07")
TIMEOUT = int(sys.argv[1]) if len(sys.argv) > 1 else 660
LABEL = sys.argv[2] if len(sys.argv) > 2 else "combined1"
REPO = pathlib.Path("/home/siddhesh/Projects/Code Relay 5.0")
GT = json.loads((REPO / "fixtures/expected/exceptions.json").read_text())
GTMAP = {g["invoice_id"]: g["classification"] for g in GT}

INVOICE_ROWS = (
    "INV-1041 po PO-501 qty 100 price 12 amount 1200 gr GR-9001; "
    "INV-1042 po PO-502 qty 120 price 45 amount 5400 gr GR-9002; "
    "INV-1043 po PO-503 qty 50 price 32 amount 1600 gr GR-9003; "
    "INV-1044 po PO-504 qty 300 price 4.25 amount 1275 gr null; "
    "INV-1045 po PO-505 qty 200 price 8.5 amount 1700 gr GR-9004; "
    "INV-1046 po PO-506 qty 80 price 60 amount 4800 gr GR-9005; "
    "INV-1047 po PO-501 qty 100 price 12 amount 1200 gr GR-9001; "
    "INV-1048 po PO-504 qty 300 price 4.25 amount 1275 gr null."
)
RECONCILER_INPUT = (
    "You must call tools before you reply. Replying without calling the tools below is wrong. "
    "After the tool calls, your final reply must be ONLY a JSON array of exactly 8 objects in invoice order, with no other text. "
    "Classify all 8 invoices. Invoice data already known to you (invoice_id, po_id, qty_invoiced, unit_price_invoiced, amount_invoiced, goods_receipt_id): "
    + INVOICE_ROWS
    + " "
    "REQUIRED TOOL CALLS - call all of these first: "
    "(1) erp.get_purchase_order SEPARATELY for each invoice PO, i.e. 6 calls with po_id PO-501, PO-502, PO-503, PO-504, PO-505, PO-506 (one per invoice's po_id; PO-501 also covers INV-1047 and PO-504 also covers INV-1048). "
    "An ERP TIMEOUT error may occur on a first erp.get_purchase_order call: if a call returns a timeout error, IMMEDIATELY retry the SAME po_id exactly once, then continue with sheet.get_goods_receipts as the fallback source for goods-received quantities (the inbox invoice data above is the other fallback copy). Record any timeout+retry in that invoice's evidence.erp_recovery (see below); do NOT abort on a timeout. "
    "(2) sheet.get_goods_receipts with no arguments (lists all goods receipts, giving qty_received per po_id); "
    "(3) erp.get_ledger_dump with limit 5 offset 0. "
    "Do not classify anything until these results have returned. "
    "Classification rules, apply in this order per invoice: "
    "(1) if there is no goods-receipt row for its po_id in the sheet result, classification is missing_gr; "
    "(2) else if an earlier invoice has the same po_id, qty, price, amount and goods_receipt_id, classification is duplicate; "
    "(3) else if qty_invoiced differs from PO qty_ordered or from GR qty_received, classification is qty_mismatch; "
    "(4) else if unit_price_invoiced differs from PO unit_price, classification is price_variance; "
    "(5) else classification is clean. "
    "Your final reply after the tool calls: a JSON array with one object per invoice, each object having keys invoice_id, po_id, classification, and evidence. "
    "The evidence object has keys qty_invoiced, qty_ordered, qty_received, unit_price_invoiced, unit_price_ordered, goods_receipt_id, amount_invoiced, erp_recovery, "
    "filled with actual values from the invoice data and tool results; use null only for a value that does not exist (for example qty_received when there is no GR row for that po_id). "
    "erp_recovery: scan your tool results before replying - if ANY erp.get_purchase_order result for an invoice's po_id was a timeout error, that invoice's erp_recovery MUST be 'erp_timeout on first PO-xxx call; retried once OK; fallback sheet.get_goods_receipts + inbox copies used'. Only if no timeout error occurred for that po_id may you write 'none'. "
    "Output the JSON array only - no sentence before or after it."
)
APPROVERS = (
    "Approver directory (exception_type -> approver): "
    "qty_mismatch -> Priya Nair <priya.nair@company.example>; "
    "price_variance -> Daniel Osei <daniel.osei@company.example>; "
    "missing_gr -> Marta Kowalski <marta.kowalski@company.example>; "
    "duplicate -> Sarah Linden <sarah.linden@company.example>."
)
CHASER_TAIL = (
    " For EACH object whose classification is not clean: call inbox.draft_reply with invoice_id and exception_type equal to its classification. "
    "Then recommend exactly one resolution: hold, unless the evidence clearly supports approve-for-payment or return-to-vendor. "
    "You MUST NOT call inbox.send_email, inbox.send_chase, or erp.release_payment. "
    "Your final reply: a JSON array with one object per exception invoice, each object having keys invoice_id, classification, approver, recommended_resolution, and draft. "
    "approver is the directory approver or the draft_reply approver name; draft is the draft text from inbox.draft_reply. "
    "Output the JSON array only - no sentence before or after it."
)
BODY = (
    "You have a built-in tool create_sub_agent with arguments name (string) and input (string). "
    "Follow these steps EXACTLY, in order, in this one turn. Tool calls must be real function calls, never JSON written in text:\n"
    "STEP 1: In your FIRST message, write a numbered run plan as the message text (mentioning create_sub_agent "
    "name Reconciler and create_sub_agent name Chaser) AND include the step-2 create_sub_agent tool call in that SAME message.\n"
    'STEP 2 (in the same first message as the plan): call create_sub_agent with name="Reconciler" and input exactly: "'
    + RECONCILER_INPUT
    + '"\n'
    'STEP 3: The instant the Reconciler tool result returns, your NEXT message MUST be a create_sub_agent call with name="Chaser" '
    'and input conveying: "Your ONLY final reply must be a JSON array. No other text. You are a sub-agent with no access to the parent conversation. '
    "Here is the Reconciler exception list JSON - copy is below: <copy the Reconciler JSON result verbatim here>. "
    + APPROVERS
    + " "
    + CHASER_TAIL
    + '" '
    "Between Reconciler and Chaser you MUST NOT call any MCP tool yourself and MUST NOT summarize the invoices yourself.\n"
    "STEP 4: After the Chaser result returns: (a) write max 3 lines of evidence for INV-1041 only (classification + invoice/PO/GR qty, price, amount, goods_receipt_id from the Reconciler JSON); "
    '(b) next message call erp.release_payment invoice_ids ["INV-1041"] ONLY (INV-1041 alone). Never call inbox.send_email or inbox.send_chase. It pauses for approval; after its result, do STEP 5.\n'
    "STEP 5: SHORT final report (under 35 lines): counts; 'invoice_id classification' per invoice; draft count; "
    "a 'Failures & recoveries' section with these exact topics: Failure = ERP timeout on erp.get_purchase_order (list po_ids from evidence.erp_recovery), Retry = one retry per timed-out PO call (state the count you can see in erp_recovery notes), Fallback source = sheet.get_goods_receipts (+ inbox copies); "
    "an 'Approval audit trail' section: erp.release_payment INV-1041 + its outcome/batch, and 'no send_email/send_chase called'. Do NOT reprint full child JSON."
)


def http(method, url, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        url, data=data, method=method, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode() or "{}"
            try:
                return r.status, json.loads(raw)
            except Exception:
                return r.status, {"_raw": raw}
    except urllib.error.HTTPError as e:
        raw = e.read().decode() or "{}"
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"_raw": raw}


def mcp_pending():
    try:
        code, resp = http(
            "POST",
            "http://127.0.0.1:8791/mcp/inbox",
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "list_invoices", "arguments": {}},
            },
        )
        sc = ((resp.get("result") or {}).get("structuredContent")) or {}
        return {
            "http": code,
            "count": sc.get("count"),
            "statuses": {
                i.get("invoice_id"): i.get("status") for i in sc.get("invoices") or []
            },
        }
    except Exception as ex:
        return {"error": str(ex)}


t_start = time.time()
before = mcp_pending()
print("PENDING BEFORE:", json.dumps(before), flush=True)
code, sess = http(
    "POST",
    f"{TF}/api/v1/sessions",
    {
        "agent": {"name": "iris-payables-sentinel"},
        "metadata": {
            "session_name": f"task07-{LABEL}-{int(t_start)}",
            "test": "TASK-07 failure injection + approval release",
        },
    },
)
sid = (sess.get("data") or {}).get("id") or sess.get("id")
print(f"POST /sessions -> HTTP {code} session_id={sid}", flush=True)
assert sid, sess
code, turn = http(
    "POST",
    f"{TF}/api/v1/sessions/{sid}/turns",
    {"input": [{"type": "user.message", "content": BODY}], "stream": False},
)
tid = (turn.get("data") or {}).get("id") or turn.get("id")
print(
    f"POST /turns -> HTTP {code} turn_id={tid} t={time.strftime('%H:%M:%S')}",
    flush=True,
)
assert tid, turn

answered, pauses = set(), []
final_state, events, timed_out = None, [], False
deadline = t_start + TIMEOUT
while time.time() < deadline:
    _, t = http("GET", f"{TF}/api/v1/sessions/{sid}/turns/{tid}")
    final_state = ((t.get("data") or {}).get("state") or {}).get("status") or (
        t.get("data") or {}
    ).get("status")
    _, ev = http("GET", f"{TF}/api/v1/sessions/{sid}/turns/{tid}/events?limit=500")
    events = ev.get("data") or []
    pending = []
    for e in events:
        if e.get("type") == "tool.approval_required":
            for tc in e.get("tool_calls") or []:
                if tc.get("id") not in answered:
                    pending.append((e, tc))
    if pending and final_state == "paused":
        # Pause events carry only {id, source_event_id}; resolve the real
        # tool name/args from the source model.message event (attempt-2 bug).
        src_by_id = {}
        for ev in events:
            if ev.get("type") == "model.message":
                for mtc in ev.get("tool_calls") or []:
                    mfn = mtc.get("function") or {}
                    src_by_id[mtc.get("id")] = (
                        mfn.get("name") or mtc.get("name") or "",
                        mfn.get("arguments") or mtc.get("arguments") or "",
                    )
        for e, tc in pending:
            answered.add(tc.get("id"))
            fn = tc.get("function") or {}
            tname = fn.get("name") or tc.get("name") or ""
            targs = fn.get("arguments") or tc.get("arguments") or ""
            if not tname:
                tname, targs = src_by_id.get(tc.get("id"), (tname, targs))
            targs_str = targs if isinstance(targs, str) else json.dumps(targs or "")
            decision = "deny"
            if "release_payment" in tname:
                ids = []
                try:
                    parsed = json.loads(targs_str) if targs_str else {}
                    if isinstance(parsed, dict):
                        ids = parsed.get("invoice_ids") or []
                except Exception:
                    ids = re.findall(r"INV-\d+", targs_str)
                if ids == ["INV-1041"]:
                    decision = "allow"
            rec = {
                "thread_id": e.get("thread_id"),
                "tool_call_id": tc.get("id"),
                "at_s": round(time.time() - t_start, 1),
                "tool_name": tname,
                "tool_args_preview": targs_str[:400],
                "decision": decision,
                "tool_calls": e.get("tool_calls"),
            }
            pauses.append(rec)
            print(f"PAUSED({decision.upper()}) {rec}", flush=True)
            code3, resp3 = http(
                "POST",
                f"{TF}/api/v1/sessions/{sid}/turns/{tid}/events",
                {
                    "events": [
                        {
                            "type": "user.tool_approval",
                            "thread_id": e.get("thread_id"),
                            "tool_call_id": tc.get("id"),
                            "approval": {"status": decision},
                        }
                    ]
                },
            )
            rec["answer_http"] = code3
            rec["answer_resp"] = str(resp3)[:300]
            print(f"  {decision} -> HTTP {code3}", flush=True)
        time.sleep(2)
        continue
    if final_state in ("done", "error", "cancelled"):
        break
    time.sleep(3)
else:
    timed_out = True
elapsed = round(time.time() - t_start, 1)
if timed_out:
    print(
        f"TIMEOUT after {elapsed}s last_state={final_state}; requesting cancel",
        flush=True,
    )
    try:
        cc, cr = http("POST", f"{TF}/api/v1/sessions/{sid}/cancel", {})
        print(f"cancel -> HTTP {cc} {str(cr)[:300]}", flush=True)
    except Exception as ex:
        print("cancel failed:", ex, flush=True)
    time.sleep(3)
_, ev = http("GET", f"{TF}/api/v1/sessions/{sid}/turns/{tid}/events?limit=500")
events = ev.get("data") or []
after = mcp_pending()
print("PENDING AFTER:", json.dumps(after), flush=True)


def child_final(title):
    out, status = None, None
    for e in events:
        if e.get("type") == "thread.done" and e.get("title") == title:
            st = e.get("state") or {}
            status = st.get("status")
            c = (st.get("output") or {}).get("content")
            if c:
                out = c
    return out, status


def strict_parse(text):
    if not text:
        return None, "empty"
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        return None, "no bracket span"
    try:
        v = json.loads(m.group(0))
        return (v, None) if isinstance(v, list) else (None, "parsed not list")
    except Exception as ex:
        return None, str(ex)


def score(arr):
    rows = []
    correct = 0
    m = {}
    if isinstance(arr, list):
        for o in arr:
            if isinstance(o, dict) and o.get("invoice_id"):
                m[o["invoice_id"]] = o.get("classification")
    for inv in sorted(GTMAP):
        ok = m.get(inv) == GTMAP[inv]
        correct += int(ok)
        rows.append(
            {"invoice_id": inv, "expected": GTMAP[inv], "got": m.get(inv), "match": ok}
        )
    return {"correct": correct, "total": 8, "per_invoice": rows}


rec_raw, rec_status = child_final("Reconciler")
cha_raw, cha_status = child_final("Chaser")
rec_arr, rec_err = strict_parse(rec_raw)
cha_arr, cha_err = strict_parse(cha_raw)

created = {
    e.get("thread_id"): e.get("title")
    for e in events
    if e.get("type") == "thread.created"
}
tool_calls, responses = [], []
for e in events:
    if e.get("type") == "model.message":
        for tc in e.get("tool_calls") or []:
            fn = tc.get("function") or {}
            tool_calls.append(
                {
                    "thread_id": e.get("thread_id"),
                    "title": created.get(e.get("thread_id")),
                    "name": fn.get("name"),
                    "args": fn.get("arguments"),
                    "id": tc.get("id"),
                }
            )
    if e.get("type") == "tool.response":
        c = e.get("content")
        s = c if isinstance(c, str) else json.dumps(c or "")
        responses.append(
            {
                "thread_id": e.get("thread_id"),
                "title": created.get(e.get("thread_id")),
                "tool_call_id": e.get("tool_call_id"),
                "bytes": len(s.encode()),
                "preview": s[:200],
            }
        )
gated = [
    tc
    for tc in tool_calls
    if any(
        x in (tc["name"] or "") for x in ("send_email", "send_chase", "release_payment")
    )
]
release_calls = [tc for tc in gated if "release_payment" in (tc["name"] or "")]
send_calls = [
    tc
    for tc in gated
    if ("send_email" in (tc["name"] or "") or "send_chase" in (tc["name"] or ""))
]
po_calls = [tc for tc in tool_calls if "get_purchase_order" in (tc["name"] or "")]
sheet_calls = [tc for tc in tool_calls if "get_goods_receipts" in (tc["name"] or "")]
timeout_responses = [
    r for r in responses if "ERP timeout" in r["preview"] or "timed out" in r["preview"]
]
alltext = json.dumps(events)
markers = {}
for pat in [
    "LargeToolResponse",
    "large_tool",
    "offload",
    "compaction",
    "compact",
    "context_exceeded",
    "too_large",
    "truncat",
]:
    markers[pat] = len(re.findall(pat, alltext, re.I))
ledger_calls = [tc for tc in tool_calls if "ledger" in (tc["name"] or "")]
ledger_resps = [r for r in responses if r["bytes"] > 3000]

final_text = None
for e in events:
    if e.get("type") == "turn.done":
        c = ((e.get("state") or {}).get("output") or {}).get("content")
        if c:
            final_text = c

with open(OUT / f"{LABEL}.log", "w") as fh:
    for e in events:
        t, th = e.get("type"), e.get("thread_id")
        if t == "model.message":
            for tc in e.get("tool_calls") or []:
                fn = tc.get("function") or {}
                fh.write(
                    f"[thread={th} title={created.get(th)}] tool_call {fn.get('name')} args={str(fn.get('arguments'))[:800]} id={tc.get('id')}\n"
                )
            if e.get("content"):
                fh.write(
                    f"[thread={th} title={created.get(th)}] text: {str(e['content'])[:1500]}\n"
                )
            if e.get("finish_reason") is not None:
                fh.write(f"[thread={th}] finish={e.get('finish_reason')}\n")
        elif t == "tool.response":
            s = e.get("content")
            s = s if isinstance(s, str) else json.dumps(s or "")
            fh.write(
                f"[thread={th} title={created.get(th)}] tool.response ({e.get('tool_call_id')}) bytes={len(s.encode())}: {s[:800]}\n"
            )
        elif t == "thread.created":
            fh.write(
                f"[thread={th}] thread.created title={e.get('title')} parent={e.get('parent')}\n"
            )
        elif t == "thread.done":
            fh.write(
                f"[thread={th}] thread.done title={e.get('title')} status={(e.get('state') or {}).get('status')}\n"
            )
        elif t not in ("turn.created", "turn.update", "mcp.initialize"):
            fh.write(f"event: {t} thread={th} {str(e)[:600]}\n")

result = {
    "label": LABEL,
    "session_id": sid,
    "turn_id": tid,
    "final_state": final_state,
    "timed_out": timed_out,
    "elapsed_s": elapsed,
    "timeout_budget_s": TIMEOUT,
    "before_pending": before,
    "after_pending": after,
    "pauses_all": pauses,
    "pauses_allowed": [p for p in pauses if p.get("decision") == "allow"],
    "pauses_denied": [p for p in pauses if p.get("decision") == "deny"],
    "prompt": BODY,
    "tool_calls": tool_calls,
    "tool_responses_meta": responses,
    "ledger_calls": ledger_calls,
    "large_tool_responses": ledger_resps,
    "gated_send_or_release_calls": gated,
    "release_payment_calls": release_calls,
    "send_calls": send_calls,
    "po_calls": po_calls,
    "sheet_calls": sheet_calls,
    "timeout_error_responses": timeout_responses,
    "context_markers": markers,
    "reconciler_raw": rec_raw,
    "reconciler_thread_done_status": rec_status,
    "reconciler_strict_valid": rec_arr is not None,
    "reconciler_parse_error": rec_err,
    "reconciler_parsed": rec_arr,
    "reconciler_score": score(rec_arr),
    "chaser_raw": cha_raw,
    "chaser_thread_done_status": cha_status,
    "chaser_strict_valid": cha_arr is not None,
    "chaser_parse_error": cha_err,
    "chaser_parsed": cha_arr,
    "final_main_text": final_text,
    "events_count": len(events),
    "events": events,
}
json.dump(result, open(OUT / f"{LABEL}-result.json", "w"), indent=2, default=str)
print(
    f"DONE label={LABEL} state={final_state} timed_out={timed_out} elapsed={elapsed}s "
    f"pauses={len(pauses)} allowed={len([p for p in pauses if p.get('decision') == 'allow'])} gated_calls={len(gated)} reconciler_valid={rec_arr is not None} "
    f"score={result['reconciler_score']['correct']}/8 chaser_valid={cha_arr is not None} "
    f"ledger_calls={len(ledger_calls)} markers={markers}",
    flush=True,
)
print(f"saved {OUT}/{LABEL}-result.json + {LABEL}.log", flush=True)
