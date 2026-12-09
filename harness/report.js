#!/usr/bin/env node
/**
 * TASK-08 — AP exception sweep report generator (zero deps, Node >= 18).
 *   node harness/report.js --events <run-result.json> [--final-text <file>]
 *                          --out reports/latest.md [--run N]
 * Reads a captured TrueForge run (TASK-06 wrapper shape or bare events
 * array) and writes a <2-minute markdown report (+ per-run `run-<N>.md`
 * beside --out when --run is given). Nothing is invented: anything absent
 * from the capture renders as `[not captured]`.
 */
"use strict";

const fs = require("node:fs");
const path = require("node:path");

// The 8-invoice synthetic batch defined by fixtures/plan. Used ONLY to list
// rows for invoices missing from a partial capture (marked [not captured]);
// never to fill classification, evidence, or action fields.
const KNOWN_INVOICE_IDS = [
  "INV-1041", "INV-1042", "INV-1043", "INV-1044",
  "INV-1045", "INV-1046", "INV-1047", "INV-1048",
];
const GATED_MARKERS = ["release_payment", "send_email", "send_chase"];

// ---------------------------------------------------------------- utilities
const isObj = (v) => typeof v === "object" && v !== null && !Array.isArray(v);
const asArray = (v) => (Array.isArray(v) ? v : []);
const str = (v) => (typeof v === "string" ? v : v == null ? "" : String(v));

function pick(obj, keys) {
  if (!isObj(obj)) return undefined;
  for (const k of keys) if (obj[k] !== undefined && obj[k] !== null) return obj[k];
  return undefined;
}

/** First value for any of `keys` within depth 2 of nested objects. */
function deepFind(obj, keys, depth = 2) {
  if (!isObj(obj) || depth < 0) return undefined;
  const direct = pick(obj, keys);
  if (direct !== undefined) return direct;
  for (const v of Object.values(obj)) {
    if (isObj(v)) {
      const hit = deepFind(v, keys, depth - 1);
      if (hit !== undefined) return hit;
    }
  }
  return undefined;
}

function parseMaybeJson(v) {
  if (typeof v !== "string") return v;
  const t = v.trim();
  if (!t.startsWith("{") && !t.startsWith("[")) return v;
  try { return JSON.parse(t); } catch { return v; }
}

/** Parse a text that should be a JSON array (possibly fenced). */
function parseJsonArrayText(text) {
  if (typeof text !== "string") return null;
  let t = text.trim();
  const fence = t.match(/```(?:json)?\s*([\s\S]*?)```/i);
  if (fence) t = fence[1].trim();
  const start = t.indexOf("[");
  const end = t.lastIndexOf("]");
  if (start === -1 || end <= start) return null;
  try {
    const v = JSON.parse(t.slice(start, end + 1));
    return Array.isArray(v) ? v : null;
  } catch { return null; }
}

function normalizeToolName(raw) {
  const name = str(raw).trim();
  if (!name) return "";
  return name.replace(/^(erp|inbox|sheet)_(.+)$/, "$1.$2");
}

const isGatedTool = (name) =>
  GATED_MARKERS.some((m) => normalizeToolName(name).includes(m));

function argsToText(args) {
  if (args == null) return "";
  if (typeof args === "string") return args.trim();
  try { return JSON.stringify(args); } catch { return String(args); }
}

function truncate(s, n) {
  const t = str(s);
  return t.length > n ? `${t.slice(0, n)}… [truncated; full text in source events]` : t;
}

const cell = (v) => truncate(str(v == null ? "[not captured]" : v).replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|"), 240);
const fmtVal = (v) => (v === null || v === undefined ? "null" : str(v).replace(/\|/g, "\\|"));
const invoiceIdsIn = (text) => [...new Set(str(text).match(/INV-\d+/g) || [])];
const snippetAround = (text, index, radius = 90) =>
  str(text).slice(Math.max(0, index - radius), index + radius)
    .replace(/\s+/g, " ").replace(/\|/g, "/").trim();

// ------------------------------------------------------------ event shaping
function threadTitleMap(events) {
  const map = new Map();
  for (const e of events) {
    if (e && e.type === "thread.created" && e.thread_id) {
      const title = pick(e, ["title"]) || (isObj(e.agent_info) ? e.agent_info.name : "");
      if (title) map.set(e.thread_id, str(title));
    }
  }
  return map;
}

function eventOutputContent(e) {
  if (!isObj(e)) return "";
  const out = isObj(e.state) ? e.state.output : undefined;
  if (isObj(out) && typeof out.content === "string") return out.content;
  if (typeof out === "string") return out;
  return "";
}

/** {id, name, args, argsText, thread_id, title, timestamp}[] deduped by id. */
function collectToolCalls(events, wrapper, titles) {
  const byId = new Map();
  const list = [];
  const add = (tc) => {
    if (!tc || !tc.name) return;
    const key = tc.id || `${tc.thread_id}|${tc.name}|${tc.argsText}`;
    if (byId.has(key)) return;
    byId.set(key, tc);
    list.push(tc);
  };
  for (const e of events) {
    if (!e || e.type !== "model.message") continue;
    for (const call of asArray(e.tool_calls)) {
      const fn = isObj(call.function) ? call.function : call;
      const args = pick(fn, ["arguments", "args", "input"]) ?? pick(call, ["arguments", "args"]);
      add({
        id: str(pick(call, ["id", "tool_call_id"]) || ""),
        name: normalizeToolName(pick(fn, ["name", "tool", "tool_name"]) || pick(call, ["name", "tool"])),
        args, argsText: argsToText(args),
        thread_id: str(e.thread_id || ""), title: titles.get(e.thread_id) || "",
        timestamp: str(e.created_at || ""),
      });
    }
  }
  const addWrapperCall = (c, title) => {
    if (typeof c === "string") {
      add({ id: "", name: normalizeToolName(c), args: "", argsText: "", thread_id: "", title: title || "", timestamp: "" });
      return;
    }
    if (!isObj(c)) return;
    const args = pick(c, ["args", "arguments", "input", "parameters"]);
    add({
      id: str(pick(c, ["id", "tool_call_id"]) || ""),
      name: normalizeToolName(pick(c, ["name", "tool_name", "tool"]) || (isObj(c.function) ? c.function.name : "")),
      args, argsText: argsToText(args ?? (isObj(c.function) ? c.function.arguments : "")),
      thread_id: str(c.thread_id || ""), title: str(c.title || title || ""),
      timestamp: str(pick(c, ["created_at", "timestamp"]) || ""),
    });
  };
  for (const c of asArray(wrapper.tool_calls)) addWrapperCall(c);
  for (const c of asArray(wrapper.gated_send_or_release_calls)) addWrapperCall(c);
  return list;
}

function isInvoiceRow(v, { needPo = false } = {}) {
  return isObj(v) && typeof v.invoice_id === "string"
    && (!needPo || v.po_id !== undefined || v.evidence !== undefined);
}

function firstJsonArray(candidates, predicate) {
  for (const { label, value } of candidates) {
    const arr = Array.isArray(value) ? value : parseJsonArrayText(value);
    if (arr && arr.length && arr.every(predicate)) return { list: arr, source: label };
    if (arr && arr.length && arr.some(predicate)) {
      const filtered = arr.filter(predicate);
      if (filtered.length) return { list: filtered, source: label };
    }
  }
  return { list: null, source: "[not captured]" };
}

function extractClassifications(wrapper, events, titles) {
  const candidates = [
    { label: "source reconciler_parsed", value: wrapper.reconciler_parsed },
    { label: "source reconciler_raw", value: wrapper.reconciler_raw },
  ];
  for (const e of events) {
    if (e && e.type === "thread.done"
      && (str(e.title) === "Reconciler" || titles.get(e.thread_id) === "Reconciler")) {
      candidates.push({ label: "Reconciler thread.done output", value: eventOutputContent(e) });
    }
  }
  for (const e of events) {
    if (e && e.type === "model.message" && titles.get(e.thread_id) === "Reconciler") {
      candidates.push({ label: "Reconciler model.message content", value: e.content });
    }
  }
  for (const e of events) {
    if (e && (e.type === "thread.done" || e.type === "model.message")) {
      candidates.push({ label: `${e.type} content`, value: eventOutputContent(e) || e.content });
    }
  }
  return firstJsonArray(candidates, (v) => isInvoiceRow(v, { needPo: true }));
}

function extractChaser(wrapper, events, titles) {
  const candidates = [
    { label: "source chaser_parsed", value: wrapper.chaser_parsed },
    { label: "source chaser_raw", value: wrapper.chaser_raw },
  ];
  for (const e of events) {
    if (e && e.type === "thread.done"
      && (str(e.title) === "Chaser" || titles.get(e.thread_id) === "Chaser")) {
      candidates.push({ label: "Chaser thread.done output", value: eventOutputContent(e) });
    }
  }
  for (const e of events) {
    if (e && e.type === "model.message" && titles.get(e.thread_id) === "Chaser") {
      candidates.push({ label: "Chaser model.message content", value: e.content });
    }
  }
  const pred = (v) => isObj(v) && typeof v.invoice_id === "string"
    && (v.approver !== undefined || v.recommended_resolution !== undefined || v.recommended_action !== undefined);
  const hit = firstJsonArray(candidates, pred);
  const byInvoice = new Map();
  for (const row of hit.list || []) byInvoice.set(row.invoice_id, row);
  return { byInvoice, source: hit.source };
}

// ---------------------------------------------------------- approval audit
function extractToolInfo(obj) {
  if (typeof obj === "string") return { tool: normalizeToolName(obj), args: "", argsText: obj, tool_call_id: "", timestamp: "" };
  if (!isObj(obj)) return { tool: "", args: undefined, argsText: "", tool_call_id: "", timestamp: "" };
  const nested = pick(obj, ["tool_call", "toolCall", "call", "function"]);
  const toolRaw = pick(obj, ["tool_name", "toolName", "tool"])
    || (typeof nested === "object" && nested !== null ? pick(nested, ["name", "tool_name", "tool"]) : undefined)
    || pick(obj, ["name"]);
  const args = pick(obj, ["args", "arguments", "input", "parameters"])
    ?? (isObj(nested) ? pick(nested, ["arguments", "args", "input"]) : undefined)
    ?? (isObj(obj.content) ? pick(obj.content, ["args", "arguments", "input"]) : undefined);
  const idFromNested = isObj(nested) ? pick(nested, ["id", "tool_call_id"]) : undefined;
  return {
    tool: normalizeToolName(toolRaw || ""),
    args,
    argsText: argsToText(args),
    tool_call_id: str(pick(obj, ["tool_call_id", "toolCallId", "call_id"]) || idFromNested || ""),
    timestamp: str(pick(obj, ["created_at", "timestamp", "ts", "time"]) || ""),
  };
}

function normalizeDecision(v) {
  if (typeof v === "boolean") return v ? "allow" : "deny";
  const s = str(v).toLowerCase();
  if (/deny|denied|reject/.test(s)) return "deny";
  if (/allow|approve|approved/.test(s)) return "allow";
  return null;
}

function extractDecision(event) {
  const direct = deepFind(event, ["status", "decision", "approved", "result", "action"], 3);
  return normalizeDecision(direct);
}

/* Correlate tool.approval_required with user.tool_approval decisions (by
 * tool_call_id, else FIFO), then merge wrapper pauses_denied/gated calls.
 * Row: {timestamp, tool, args, argsText, decision, tool_call_id, thread_id} */
function parseAuditTrail(events, wrapper = {}) {
  const evs = asArray(events);
  const rows = [];
  const byCallId = new Map();
  const addRow = (info, thread_id, decision = null) => {
    const row = {
      timestamp: info.timestamp || "", tool: info.tool || "[not captured]",
      args: info.args, argsText: info.argsText || "", decision,
      tool_call_id: info.tool_call_id || "", thread_id: thread_id || "",
    };
    rows.push(row);
    if (row.tool_call_id) byCallId.set(row.tool_call_id, row);
    return row;
  };

  for (const e of evs) {
    if (!isObj(e) || typeof e.type !== "string") continue;
    if (e.type.includes("approval_required")) {
      addRow(extractToolInfo(e), e.thread_id);
    } else if (e.type.includes("tool_approval")) {
      const info = extractToolInfo(e);
      const decision = extractDecision(e);
      let row = info.tool_call_id ? byCallId.get(info.tool_call_id) : undefined;
      if (!row) row = rows.find((r) => r.decision === null) || null;
      if (row) {
        if (decision) row.decision = decision;
        if (!row.tool && info.tool) row.tool = info.tool;
      } else {
        addRow(info, e.thread_id, decision);
      }
    }
  }

  const sameCall = (row, info) =>
    (info.tool_call_id && row.tool_call_id === info.tool_call_id)
    || (row.tool === info.tool && row.argsText && info.argsText && row.argsText === info.argsText);

  for (const entry of asArray(wrapper.pauses_denied)) {
    const info = extractToolInfo(entry);
    const existing = rows.find((r) => sameCall(r, info));
    if (existing) { existing.decision = "deny"; continue; }
    addRow(info, isObj(entry) ? entry.thread_id : "", "deny");
  }
  for (const entry of asArray(wrapper.gated_send_or_release_calls)) {
    const info = extractToolInfo(entry);
    if (!info.tool || !isGatedTool(info.tool)) continue;
    if (rows.some((r) => sameCall(r, info))) continue;
    addRow(info, isObj(entry) ? entry.thread_id : "", null);
  }
  return rows;
}

// ------------------------------------------------------------ failure scan
function collectSearchTexts(events, wrapper, finalText, titles) {
  const texts = [];
  const push = (label, text, timestamp, idx) => {
    const t = typeof text === "string" ? text : (text == null ? "" : (() => { try { return JSON.stringify(text); } catch { return String(text); } })());
    if (t.trim()) texts.push({ label, text: t, timestamp: timestamp || "", idx });
  };
  events.forEach((e, idx) => {
    if (!isObj(e)) return;
    if (e.type === "tool.response") push(`tool.response ${e.tool_call_id || ""}`, str(e.content), e.created_at, idx);
    else if (e.type === "model.message") push(`model.message (${titles.get(e.thread_id) || e.thread_id || "main"})`, str(e.content), e.created_at, idx);
    else if (e.type === "thread.done" || e.type === "turn.done") push(`${e.type} output`, eventOutputContent(e), e.created_at, idx);
  });
  if (wrapper.final_main_text && wrapper.final_main_text !== finalText) {
    push("final_main_text", str(wrapper.final_main_text), "", events.length);
  }
  push("root final text", finalText, "", events.length + 1);
  return texts;
}

function collectFailureInfo(events, wrapper, finalText, titles, toolCalls) {
  const texts = collectSearchTexts(events, wrapper, finalText, titles);
  const markers = [], errors = [], retries = [], fallbacks = [];
  const seen = new Set();
  const note = (arr, entry) => {
    const key = `${entry.kind}|${entry.snippet}`;
    if (seen.has(key)) return;
    seen.add(key);
    arr.push(entry);
  };
  let firstErrorIdx = -1;
  let firstErrorTs = "";
  for (const t of texts) {
    const lower = t.text.toLowerCase();
    const injectIdx = t.text.indexOf("[INJECT]");
    if (injectIdx !== -1) {
      note(markers, { kind: "inject", label: t.label, snippet: snippetAround(t.text, injectIdx), timestamp: t.timestamp });
    }
    const errMatch = t.text.match(/timed?\s*out|timeout|MOCK_FAIL|\[INJECT\]|inject\w*|"error"\s*:/i);
    const isToolResp = t.label.startsWith("tool.response");
    if (errMatch && (isToolResp || injectIdx !== -1 || /timeout|timed?\s*out|MOCK_FAIL|inject\w*/i.test(t.text))) {
      note(errors, { kind: "error", label: t.label, snippet: snippetAround(t.text, errMatch.index || 0), timestamp: t.timestamp });
      if (firstErrorIdx === -1 || t.idx < firstErrorIdx) { firstErrorIdx = t.idx; firstErrorTs = t.timestamp; }
    }
    const retryMatch = t.text.match(/retry|retried|second attempt|retrying/i);
    if (retryMatch) {
      note(retries, { kind: "retry", label: t.label, snippet: snippetAround(t.text, retryMatch.index || 0), timestamp: t.timestamp });
    }
    const fbMatch = lower.match(/fallback/);
    if (fbMatch) {
      note(fallbacks, { kind: "fallback", label: t.label, snippet: snippetAround(t.text, fbMatch.index || 0), timestamp: t.timestamp });
    }
  }
  // Derived retry: same tool+args called again while errors were present.
  if (errors.length && !retries.length) {
    const counts = new Map();
    for (const tc of toolCalls) {
      const k = `${tc.name}|${tc.argsText}`;
      counts.set(k, (counts.get(k) || 0) + 1);
    }
    for (const [k, n] of counts) {
      if (n > 1) note(retries, { kind: "retry-derived", label: "tool call sequence", snippet: `${k.split("|")[0]} called ${n} times (args: ${truncate(k.split("|").slice(1).join("|"), 80)})`, timestamp: "" });
    }
  }
  // Derived fallback: goods-receipt sheet tool called after the first error.
  if (errors.length && !fallbacks.length && firstErrorTs) {
    const sheet = toolCalls.find((tc) => tc.name.includes("get_goods_receipts") && tc.timestamp && tc.timestamp > firstErrorTs);
    if (sheet) note(fallbacks, { kind: "fallback-derived", label: "tool call sequence", snippet: `${sheet.name} called after the first captured error (fallback source in sequence)`, timestamp: sheet.timestamp });
  }
  return { markers, errors, retries, fallbacks, hasAny: markers.length + errors.length + retries.length + fallbacks.length > 0 };
}

// ------------------------------------------------------------- report parts
function evidenceSummary(row, allRows) {
  const ev = row ? row.evidence : undefined;
  if (ev === undefined || ev === null) return "[not captured]";
  if (Array.isArray(ev)) {
    if (!ev.length) return "[not captured]";
    return ev.map((p) => {
      if (!isObj(p)) return fmtVal(p);
      const field = fmtVal(p.field || "?");
      const inv = p.invoice_value !== undefined ? p.invoice_value : p.invoice;
      const po = p.po_value !== undefined ? p.po_value : p.po;
      return po !== undefined ? `${field}: invoiced ${fmtVal(inv)} vs PO ${fmtVal(po)}` : `${field}: ${fmtVal(inv)}`;
    }).join("; ");
  }
  if (!isObj(ev)) return fmtVal(ev);
  const cls = str(row.classification || "");
  const v = (k) => ev[k];
  if (cls === "qty_mismatch") {
    return `qty_invoiced=${fmtVal(v("qty_invoiced"))} vs qty_ordered=${fmtVal(v("qty_ordered"))}, qty_received=${fmtVal(v("qty_received"))}; goods_receipt_id=${fmtVal(v("goods_receipt_id"))}`;
  }
  if (cls === "price_variance") {
    return `unit_price_invoiced=${fmtVal(v("unit_price_invoiced"))} vs unit_price_ordered=${fmtVal(v("unit_price_ordered"))}; qty_invoiced=${fmtVal(v("qty_invoiced"))}, goods_receipt_id=${fmtVal(v("goods_receipt_id"))}`;
  }
  if (cls === "missing_gr") {
    return `no goods receipt: goods_receipt_id=${fmtVal(v("goods_receipt_id"))}, qty_received=${fmtVal(v("qty_received"))}; qty_invoiced=${fmtVal(v("qty_invoiced"))} vs qty_ordered=${fmtVal(v("qty_ordered"))}`;
  }
  if (cls === "duplicate") {
    const dupOf = v("duplicate_of") || duplicateOf(row, allRows);
    return `${dupOf ? `duplicate of ${fmtVal(dupOf)}; ` : ""}same PO/qty/price/amount/GR: qty_invoiced=${fmtVal(v("qty_invoiced"))}, unit_price_invoiced=${fmtVal(v("unit_price_invoiced"))}, amount_invoiced=${fmtVal(v("amount_invoiced"))}, goods_receipt_id=${fmtVal(v("goods_receipt_id"))}`;
  }
  if (cls === "clean") {
    return `qty ${fmtVal(v("qty_invoiced"))}=ordered ${fmtVal(v("qty_ordered"))}=received ${fmtVal(v("qty_received"))}; price ${fmtVal(v("unit_price_invoiced"))}=ordered ${fmtVal(v("unit_price_ordered"))}; GR=${fmtVal(v("goods_receipt_id"))}`;
  }
  const parts = Object.entries(ev).slice(0, 5).map(([k, val]) => `${k}=${fmtVal(val)}`);
  return parts.length ? parts.join("; ") : "[not captured]";
}

function duplicateOf(row, allRows) {
  if (!isObj(row) || !isObj(row.evidence)) return "";
  const ev = row.evidence;
  const keyOf = (r) => isObj(r.evidence)
    ? [r.po_id, r.evidence.qty_invoiced, r.evidence.unit_price_invoiced,
       r.evidence.amount_invoiced, r.evidence.goods_receipt_id].map(fmtVal).join("|")
    : null;
  const key = keyOf(row);
  if (!key) return "";
  for (const other of allRows) {
    if (other === row) return "";
    if (keyOf(other) === key) return other.invoice_id;
  }
  return "";
}

function resolveFinalText(wrapper, events, titles, supplied) {
  if (supplied && supplied.trim()) return { text: supplied.trim(), source: "supplied --final-text file" };
  if (typeof wrapper.final_main_text === "string" && wrapper.final_main_text.trim()) {
    return { text: wrapper.final_main_text.trim(), source: "events file final_main_text" };
  }
  for (let i = events.length - 1; i >= 0; i -= 1) {
    const e = events[i];
    if (e && e.type === "turn.done") {
      const c = eventOutputContent(e);
      if (c.trim()) return { text: c.trim(), source: "turn.done output in events" };
    }
  }
  for (let i = events.length - 1; i >= 0; i -= 1) {
    const e = events[i];
    if (e && e.type === "model.message" && (e.thread_id === "main" || !titles.get(e.thread_id))
      && typeof e.content === "string" && e.content.trim()) {
      return { text: e.content.trim(), source: "last main-thread model.message in events" };
    }
  }
  return { text: "", source: "[not captured]" };
}

function buildReport({ wrapper = {}, events = [], suppliedFinalText = "", finalTextLabel = "", run = "unknown", eventsLabel = "events file" } = {}) {
  const evs = asArray(events);
  const titles = threadTitleMap(evs);
  const toolCalls = collectToolCalls(evs, wrapper, titles);
  const audit = parseAuditTrail(evs, wrapper);
  const { list: classRows, source: classSource } = extractClassifications(wrapper, evs, titles);
  const allClassRows = classRows || [];
  const classById = new Map(allClassRows.map((r) => [r.invoice_id, r]));
  const chaser = extractChaser(wrapper, evs, titles);

  // Draft evidence: chaser rows, draft_reply tool calls, draft tool responses.
  const draftByInvoice = new Map(chaser.byInvoice);
  const draftToolCalls = toolCalls.filter((tc) => tc.name.includes("draft_reply"));
  for (const e of evs) {
    if (e && e.type === "tool.response" && typeof e.content === "string") {
      const parsed = parseMaybeJson(e.content);
      if (isObj(parsed) && parsed.invoice_id && parsed.draft_id) {
        draftByInvoice.set(parsed.invoice_id, { ...(draftByInvoice.get(parsed.invoice_id) || {}), draft_id: parsed.draft_id, invoice_id: parsed.invoice_id });
      }
    }
  }

  // Invoice universe: captured ids only (+ known batch rows flagged
  // [not captured] when a partial sweep capture clearly happened).
  const discovered = [];
  const see = (id) => { if (id && !discovered.includes(id)) discovered.push(id); };
  for (const r of allClassRows) see(r.invoice_id);
  for (const id of draftByInvoice.keys()) see(id);
  for (const r of audit) invoiceIdsIn(r.argsText).forEach(see);
  for (const tc of toolCalls) invoiceIdsIn(tc.argsText).forEach(see);
  const { text: finalText, source: finalSource } = resolveFinalText(wrapper, evs, titles, suppliedFinalText);
  invoiceIdsIn(finalText).forEach(see);

  const sweepEvidence = Boolean(wrapper.reconciler_parsed || wrapper.reconciler_raw || classRows
    || toolCalls.some((tc) => tc.name.includes("get_purchase_order") || tc.name === "create_sub_agent"));
  let invoiceIds = discovered;
  if (sweepEvidence && discovered.length > 0 && discovered.length < KNOWN_INVOICE_IDS.length) {
    invoiceIds = [...KNOWN_INVOICE_IDS.filter((id) => discovered.includes(id)),
      ...discovered.filter((id) => !KNOWN_INVOICE_IDS.includes(id)),
      ...KNOWN_INVOICE_IDS.filter((id) => !discovered.includes(id))];
  }

  const afterStatuses = isObj(wrapper.after_pending) && isObj(wrapper.after_pending.statuses)
    ? wrapper.after_pending.statuses : (isObj(wrapper.after_statuses) ? wrapper.after_statuses : {});
  const auditFor = (inv) => audit.filter((r) => invoiceIdsIn(r.argsText).includes(inv));
  const statusFor = (inv, cls) => {
    const mine = auditFor(inv);
    const denied = mine.find((r) => r.decision === "deny");
    if (denied) return `🔴 blocked — denied (${denied.tool})`;
    const rel = mine.find((r) => r.decision === "allow" && r.tool.includes("release_payment"));
    if (rel) return `🟢 released — approved (${rel.tool})`;
    const sent = mine.find((r) => r.decision === "allow" && (r.tool.includes("send_email") || r.tool.includes("send_chase")));
    if (sent) return `🟢 sent — approved (${sent.tool})`;
    const after = afterStatuses[inv] ? `; mock status after: ${afterStatuses[inv]}` : "";
    if (cls === "clean") return `⚪ clean — no release call captured${after}`;
    if (draftByInvoice.has(inv)) return `🟡 held — draft created, not sent${after}`;
    if (cls && cls !== "[not captured]") return `🟡 held — exception, no send/release captured${after}`;
    return "[not captured]";
  };

  const failure = collectFailureInfo(evs, wrapper, finalText, titles, toolCalls);
  const timestamps = evs.map((e) => e && e.created_at).filter(Boolean);
  const startedAt = timestamps[0] || str(pick(wrapper, ["started_at", "created_at", "timestamp"]) || "");
  let duration = "[not captured]";
  if (typeof wrapper.elapsed_s === "number") duration = `${wrapper.elapsed_s}s (source elapsed_s)`;
  else if (timestamps.length > 1) {
    const ms = Date.parse(timestamps[timestamps.length - 1]) - Date.parse(timestamps[0]);
    if (!Number.isNaN(ms)) duration = `${(ms / 1000).toFixed(1)}s (first→last event)`;
  }
  const modelMsg = evs.find((e) => e && e.type === "model.message" && e.model);
  const modelRaw = modelMsg ? (isObj(modelMsg.model) ? (modelMsg.model.name || modelMsg.model.id) : modelMsg.model) : pick(wrapper, ["model", "model_name"]);
  const model = modelRaw ? str(modelRaw) : "[not captured]";
  let inTok = 0, outTok = 0, usageSeen = false;
  for (const e of evs) {
    if (e && e.type === "model.message" && isObj(e.usage)) {
      usageSeen = true;
      inTok += Number(e.usage.input_tokens) || 0;
      outTok += Number(e.usage.output_tokens) || 0;
    }
  }
  const sessionId = str(wrapper.session_id || (evs.find((e) => e && e.type === "turn.created") || {}).turn_id || "");
  const turnId = str(wrapper.turn_id || (evs.find((e) => e && e.type === "turn.created") || {}).turn_id || "");

  const rows = invoiceIds.map((inv) => {
    const r = classById.get(inv);
    return {
      invoice_id: inv,
      po_id: r ? str(r.po_id || "[not captured]") : "[not captured]",
      classification: r ? str(r.classification || "[not captured]") : "[not captured]",
      evidence: r ? evidenceSummary(r, allClassRows) : "[not captured]",
      raw: r || null,
    };
  });
  const nonClean = rows.filter((r) => r.classification && r.classification !== "clean" && r.classification !== "[not captured]");
  const cleanCount = rows.filter((r) => r.classification === "clean").length;
  const allowedGated = audit.filter((r) => r.decision === "allow");
  const deniedGated = audit.filter((r) => r.decision === "deny");
  const pendingGated = audit.filter((r) => !r.decision);
  const sentCount = allowedGated.filter((r) => r.tool.includes("send_email") || r.tool.includes("send_chase")).length;
  const releasedCount = allowedGated.filter((r) => r.tool.includes("release_payment")).length;
  const draftInvoiceIds = [...draftByInvoice.keys()];
  const draftCount = draftToolCalls.length || draftInvoiceIds.length;

  const lines = [];
  lines.push(`# AP Exception Sweep Report — run ${run}`, "");
  lines.push(`- Run started (first event): ${startedAt || "[not captured]"}`);
  lines.push(`- Model: ${model}`);
  lines.push(`- Duration: ${duration}`);
  if (sessionId || turnId) lines.push(`- Session / turn: ${sessionId || "[not captured]"} / ${turnId || "[not captured]"}`);
  lines.push(`- Source events: ${eventsLabel} (${evs.length} events captured)`, "");

  lines.push("## How to read this in <2 minutes", "");
  lines.push(releasedCount
    ? `- **Released:** ${releasedCount} approved \`erp.release_payment\` call(s): ${allowedGated.filter((r) => r.tool.includes("release_payment")).map((r) => `\`${r.tool} ${truncate(r.argsText, 80)}\``).join("; ")}.`
    : "- **Released:** none — no approved `erp.release_payment` in this run (no payment released).");
  lines.push(deniedGated.length || nonClean.length
    ? `- **Blocked / held:** ${deniedGated.length} denied gated call(s); ${nonClean.length} exception invoice(s) held (not released): ${nonClean.map((r) => r.invoice_id).join(", ") || "none"}.`
    : "- **Blocked / held:** no denied gated calls and no held exceptions captured.");
  lines.push(sentCount || draftCount
    ? `- **Chased:** ${sentCount} chase/email send(s) approved; ${draftCount} draft(s) created (not sent)${draftInvoiceIds.length ? ` for ${draftInvoiceIds.join(", ")}` : ""}.`
    : "- **Chased:** no chase sends and no drafts captured in this run.", "");

  lines.push("## Exception table", "");
  lines.push(`Classification source: ${classSource}.`, "");
  lines.push("| Invoice | PO | Classification | Evidence | Status |");
  lines.push("|---|---|---|---|---|");
  if (rows.length) {
    for (const r of rows) {
      lines.push(`| ${cell(r.invoice_id)} | ${cell(r.po_id)} | ${cell(r.classification)} | ${cell(r.evidence)} | ${cell(statusFor(r.invoice_id, r.classification))} |`);
    }
  } else {
    lines.push("| [not captured] | [not captured] | [not captured] | [not captured] | [not captured] |");
  }
  lines.push("", `Counts captured: ${rows.length} invoice(s), ${cleanCount} clean, ${nonClean.length} exception(s).`, "");

  lines.push("## Evidence pointers", "");
  if (!classRows) {
    lines.push("- [not captured] — no Reconciler exception list was captured in the source events.", "");
  } else if (!nonClean.length) {
    lines.push("- No non-clean exceptions captured.", "");
  } else {
    for (const r of nonClean) {
      const chase = chaser.byInvoice.get(r.invoice_id);
      const extra = chase
        ? ` Approver: ${fmtVal(chase.approver || "[not captured]")}; recommended: ${fmtVal(chase.recommended_resolution || chase.recommended_action || "[not captured]")}${chase.draft_id ? `; draft ${fmtVal(chase.draft_id)}` : ""}.`
        : "";
      lines.push(`- **${r.invoice_id}** (${r.classification}, PO ${r.po_id}): ${r.evidence}.${extra}`);
    }
    lines.push("");
  }

  lines.push("## Actions taken", "");
  if (allowedGated.length) {
    for (const r of allowedGated) lines.push(`- ✅ allowed gated call: \`${r.tool} ${truncate(r.argsText, 160)}\` at ${r.timestamp || "[not captured]"} (decision: allow).`);
  } else {
    lines.push("- No gated payment release, email send, or chase send was taken in this run.");
  }
  if (draftToolCalls.length || draftInvoiceIds.length) {
    lines.push(`- Drafts created (ungated, not sent): ${draftCount} × \`inbox.draft_reply\`${draftInvoiceIds.length ? ` for ${draftInvoiceIds.join(", ")}` : ""}.`);
  }
  if (toolCalls.length) {
    const counts = new Map();
    for (const tc of toolCalls) counts.set(tc.name, (counts.get(tc.name) || 0) + 1);
    lines.push(`- Tool calls captured: ${toolCalls.length} total (${[...counts.entries()].map(([n, nCount]) => `${n} ×${nCount}`).join(", ")}).`);
  } else {
    lines.push("- [not captured] — no tool calls in source.");
  }
  lines.push("");

  lines.push("## Actions blocked", "");
  if (deniedGated.length) {
    for (const r of deniedGated) lines.push(`- 🔴 denied gated call (not executed): \`${r.tool} ${truncate(r.argsText, 160)}\` at ${r.timestamp || "[not captured]"} (decision: deny).`);
  } else {
    lines.push("- Approval-denied gated calls: none captured.");
  }
  if (nonClean.length) {
    const notReleased = nonClean.filter((r) => !auditFor(r.invoice_id).some((a) => a.decision === "allow" && a.tool.includes("release_payment")));
    if (notReleased.length) {
      lines.push(`- Payments held (not released) for ${notReleased.length} exception invoice(s): ${notReleased.map((r) => `${r.invoice_id} (${r.classification})`).join(", ")}.`);
    }
  }
  if (pendingGated.length) {
    for (const r of pendingGated) lines.push(`- ⏳ gated call with decision not captured (not shown as executed): \`${r.tool} ${truncate(r.argsText, 120)}\` at ${r.timestamp || "[not captured]"}.`);
  }
  lines.push("");

  lines.push("## Approval audit trail", "");
  if (audit.length) {
    lines.push("| Timestamp | Tool | Args | Decision |");
    lines.push("|---|---|---|---|");
    for (const r of audit) {
      lines.push(`| ${cell(r.timestamp || "[not captured]")} | ${cell(r.tool)} | ${cell(truncate(r.argsText || "[not captured]", 240))} | ${cell(r.decision || "[not captured]")} |`);
    }
    lines.push("", `Every captured \`tool.approval_required\` event is listed above (${audit.length} row(s)); decision from the correlated \`user.tool_approval\` event, or [not captured] when absent.`, "");
  } else {
    lines.push("no gated actions in this run — no `tool.approval_required` events were captured and no `erp.release_payment` / `inbox.send_email` / `inbox.send_chase` calls were made.", "");
  }

  lines.push("## Failure & recovery", "");
  if (!failure.hasAny) {
    lines.push("- no injected failure in this run: no `[INJECT]` markers, tool errors, retries, or fallback were captured in the source events/final text.", "");
  } else {
    for (const m of failure.markers) lines.push(`- Injection marker (${m.label}${m.timestamp ? `, ${m.timestamp}` : ""}): ${m.snippet}`);
    for (const m of failure.errors) lines.push(`- Error captured (${m.label}${m.timestamp ? `, ${m.timestamp}` : ""}): ${m.snippet}`);
    for (const m of failure.retries) lines.push(`- Retry (${m.label}${m.timestamp ? `, ${m.timestamp}` : ""}): ${m.snippet}`);
    for (const m of failure.fallbacks) lines.push(`- Fallback (${m.label}${m.timestamp ? `, ${m.timestamp}` : ""}): ${m.snippet}`);
    lines.push("");
  }

  lines.push("## Root final text (verbatim)", "");
  if (finalText) {
    lines.push(`Source: ${finalTextLabel ? `${finalTextLabel} (${finalSource})` : finalSource}. Reproduced verbatim below:`, "", finalText, "");
  } else {
    lines.push("[not captured]", "");
  }

  lines.push("## Run metadata (source)", "");
  lines.push(`- Events: ${evs.length}; tool calls: ${toolCalls.length}; gated audit rows: ${audit.length}.`);
  lines.push(`- Classifications source: ${classSource}; Chaser source: ${chaser.source}; final-text source: ${finalSource}.`);
  if (usageSeen) lines.push(`- Token usage (summed from model.message events): input ${inTok}, output ${outTok}.`);
  lines.push("");

  return `${lines.join("\n")}\n`;
}

// --------------------------------------------------------------------- CLI
function parseCli(argv) {
  const opts = {};
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === "--events") opts.events = argv[++i];
    else if (a === "--final-text") opts.finalText = argv[++i];
    else if (a === "--out") opts.out = argv[++i];
    else if (a === "--run") opts.run = argv[++i];
    else if (a === "--help" || a === "-h") opts.help = true;
    else throw new Error(`unknown argument: ${a}`);
  }
  return opts;
}

function findEventsArray(obj, depth = 2) {
  if (depth < 0 || !isObj(obj)) return null;
  for (const key of ["events", "event"]) {
    if (Array.isArray(obj[key]) && obj[key].some((e) => isObj(e) && typeof e.type === "string")) {
      return { events: obj[key], holder: obj };
    }
  }
  for (const v of Object.values(obj)) {
    if (isObj(v)) {
      const hit = findEventsArray(v, depth - 1);
      if (hit) return hit;
    }
  }
  return null;
}

function loadEvents(file) {
  const parsed = JSON.parse(fs.readFileSync(file, "utf8"));
  if (Array.isArray(parsed)) return { wrapper: {}, events: parsed };
  if (isObj(parsed)) {
    if (typeof parsed.type === "string" && !parsed.events) return { wrapper: {}, events: [parsed] };
    const hit = findEventsArray(parsed);
    if (hit) {
      // Nested events (e.g. under `result`): use that holder as wrapper too.
      const wrapper = hit.holder === parsed ? parsed : { ...parsed, ...hit.holder };
      return { wrapper, events: hit.events };
    }
    return { wrapper: parsed, events: [] };
  }
  throw new Error("events file must be a JSON array or object");
}

function main(argv = process.argv.slice(2)) {
  let opts;
  try { opts = parseCli(argv); } catch (err) {
    console.error(`error: ${err.message}\nusage: node harness/report.js --events <run-result.json> [--final-text <file>] --out <md> [--run N]`);
    return 2;
  }
  if (opts.help || !opts.events || !opts.out) {
    console.error("usage: node harness/report.js --events <run-result.json> [--final-text <file>] --out reports/latest.md [--run N]");
    return opts.help ? 0 : 2;
  }
  if (opts.run !== undefined && !/^\d+$/.test(str(opts.run))) {
    console.error(`error: --run must be a non-negative integer, got ${opts.run}`);
    return 2;
  }
  let loaded, suppliedFinalText = "", finalTextLabel = "";
  try {
    loaded = loadEvents(opts.events);
    if (opts.finalText) {
      suppliedFinalText = fs.readFileSync(opts.finalText, "utf8");
      finalTextLabel = path.basename(opts.finalText);
    }
  } catch (err) {
    console.error(`error: ${err.message}`);
    return 1;
  }
  const runFromOut = path.basename(opts.out).match(/^run-(\d+)\.md$/);
  const run = opts.run !== undefined ? str(opts.run) : (runFromOut ? runFromOut[1] : "unknown");
  const markdown = buildReport({
    wrapper: loaded.wrapper, events: loaded.events,
    suppliedFinalText, finalTextLabel, run,
    eventsLabel: path.basename(opts.events),
  });
  const outDir = path.dirname(path.resolve(opts.out));
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(opts.out, markdown);
  let copyNote = "";
  if (/^\d+$/.test(run)) {
    const copyPath = path.join(outDir, `run-${run}.md`);
    fs.writeFileSync(copyPath, markdown);
    copyNote = ` (+ ${copyPath})`;
  }
  console.log(`wrote ${opts.out}${copyNote} — run ${run}, ${markdown.length} chars`);
  return 0;
}

if (require.main === module) process.exit(main());

module.exports = {
  buildReport,
  parseAuditTrail,
  collectToolCalls,
  collectFailureInfo,
  extractClassifications,
  normalizeToolName,
  isGatedTool,
  KNOWN_INVOICE_IDS,
};
