#!/usr/bin/env python3
"""Build the 1-page AgentCard_IRIS.pdf (A4 portrait) for Team IRIS.

Mirrors the official Agent Card template
(3d73a6ff-ee36-4569-9540-05987e822e4c.pdf, Web2 Agentic AI track):
header (team / college / members) + fields 01-14 in template order/layout.

Content is cross-checked field-by-field against
deck/CodeRelay5_IRIS_skeleton.pptx - see consistency-checklist.md.
Facts only; [TBD] where unknown. Requires reportlab.

Usage: python3 agentcard/build_agentcard.py [output.pdf]
Default output: <repo-root>/AgentCard_IRIS.pdf
"""

import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "AgentCard_IRIS.pdf"

W, H = A4  # 595.28 x 841.89
M = 32  # side margin
CW = W - 2 * M  # content width
COL = (CW - 14) / 2  # half-field width (14pt gutter)

NAVY = HexColor("#14304D")
TEAL = HexColor("#0E7C7B")
INK = HexColor("#1B2733")
MUTED = HexColor("#5A6B7A")
RULE = HexColor("#C9D4DE")
LIGHT = HexColor("#EEF3F7")

s_title = ParagraphStyle(
    "title", fontName="Helvetica-Bold", fontSize=26, leading=28, textColor=NAVY
)
s_eye = ParagraphStyle(
    "eye", fontName="Helvetica-Bold", fontSize=7.5, leading=10, textColor=TEAL
)
s_sub = ParagraphStyle(
    "sub", fontName="Helvetica", fontSize=8.5, leading=11, textColor=MUTED
)
s_head_lbl = ParagraphStyle(
    "hlbl", fontName="Helvetica-Bold", fontSize=6.8, leading=9, textColor=MUTED
)
s_head_val = ParagraphStyle(
    "hval", fontName="Helvetica-Bold", fontSize=9.5, leading=12, textColor=INK
)
s_head_val_sm = ParagraphStyle(
    "hvalsm", fontName="Helvetica", fontSize=8.2, leading=11, textColor=INK
)
s_fhead = ParagraphStyle(
    "fhead", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=NAVY
)
s_body = ParagraphStyle(
    "body", fontName="Helvetica", fontSize=8.1, leading=10.6, textColor=INK
)
s_foot = ParagraphStyle(
    "foot", fontName="Helvetica", fontSize=7, leading=9, textColor=MUTED
)


def para(text, style, x, y_top, width):
    """Draw a Paragraph with its top at y_top; return its bottom y."""
    p = Paragraph(text, style)
    _, h = p.wrap(width, 10000)
    p.drawOn(c, x, y_top - h)
    return y_top - h


def field(num, title, body_html, x, y_top, width):
    """Draw one numbered field (heading + body); return bottom y."""
    y = para(
        f'<font color="#0E7C7B">{num}</font>&nbsp;&nbsp;{title}',
        s_fhead,
        x,
        y_top,
        width,
    )
    y -= 3
    y = para(body_html, s_body, x, y, width)
    return y


def row(num_title_a, body_a, num_title_b, body_b, y_top):
    """Two side-by-side fields; return y below the taller one."""
    ba = field(*num_title_a, body_a, M, y_top, COL) if num_title_a else y_top
    bb = field(*num_title_b, body_b, M + COL + 14, y_top, COL) if num_title_b else y_top
    y = min(ba, bb) - 10
    c.setStrokeColor(RULE)
    c.setLineWidth(0.6)
    c.line(M, y + 5, W - M, y + 5)
    return y - 2


# ---------------------------------------------------------------- content
# Kept short, ASCII-safe for Helvetica extraction. Agrees with the deck
# (see consistency-checklist.md). No capability is claimed that the
# running demo does not have.
FIELDS = {
    "01": (
        "Agent name and sub-track",
        "<b>IRIS Payables Sentinel</b> - Own idea: AP exception resolution "
        "(Web2 Agentic AI &amp; Automation track).",
    ),
    "02": (
        "The job (one sentence)",
        "Reconciles each invoice against its PO and goods receipt, drafts a "
        "chase to the right approver, and pauses for human approval before "
        "releasing any payment.",
    ),
    "03": (
        "Trigger",
        'An AP clerk sends "Sweep today\'s AP exceptions" in the TrueForge '
        "chat UI; the synthetic 8-invoice batch is already in the mock inbox.",
    ),
    "04": (
        "Expected run length",
        "7 steps, 11+ tool calls, 3 data sources. Budget at least 420s "
        "(~7 min) for a full sweep on the free cloud primary (queueing / "
        "retry); one recorded run took 186.4s.",
    ),
    "05": (
        "Model(s) and why",
        "Primary: OpenRouter <b>nvidia/nemotron-3-ultra-550b-a55b:free</b> "
        "via TrueForge custom provider (free tier) - Reconciler 8/8 twice, "
        "incl. evidence. Fallback: local Ollama <b>qwen2.5:7b</b> "
        "(ollama-local, localhost:11434/v1) for privacy / offline.",
    ),
    "06": (
        "Tools and Skills used",
        "Custom MCP over HTTP (mock ERP, mock inbox, goods-receipt sheet): "
        "get_purchase_order, get_ledger_dump, release_payment*, "
        "list_invoices, draft_reply, send_email*, send_chase*, "
        "get_goods_receipts. (* = approval-gated.) Exa MCP optional; "
        "no custom Skill claimed unless shipped.",
    ),
    "07": (
        "Agent design patterns used (4 or more)",
        "<b>1. Tool Approval (Human Approval, compulsory)</b> - Step 6 gates "
        "by literal tool name before payment / send. Without it: agent pays "
        "mismatched invoices and emails vendors unreviewed.<br/>"
        "<b>2. Sub-Agents</b> - Reconciler + Chaser in isolated contexts, "
        "sequentially chained. Without it: ledger + threads + plan overflow "
        "one context; one failure kills the whole run.<br/>"
        "<b>3. MCP Tools &amp; Skills</b> - Custom mock MCP over HTTP "
        "(ERP / inbox / GR sheet). Without it: no access to those systems - "
        "the job is impossible, not degraded.<br/>"
        "<b>4. Context Engineering</b> - 520-row ledger digested in the "
        "Reconciler context; compaction on. Without it: large dump in root "
        "context loses run state and garbles the report.<br/>"
        "<b>Not claimed:</b> Memory (Zep) and Sandboxed Code Execution "
        "(Daytona) - stretch only.",
    ),
    "08": (
        "Irreversible actions gated by Human Approval",
        "<b>erp.release_payment</b> - Step 6, before any payment state "
        "change (clean invoices only).<br/>"
        "<b>inbox.send_email</b> - Step 6, per-message Allow before sending.<br/>"
        "<b>inbox.send_chase</b> - Step 6, batched Allow before chasing "
        "approver. Reads/drafts ungated. DENY blocked release (invoice "
        "unchanged); ALLOW released (local fallback); cloud ALLOW pending quota.",
    ),
    "09": (
        "Sub-agents and their roles",
        "<b>Root</b> plans, gates, resolves, reports. <b>Reconciler</b> does "
        "the 3-way match, hands back strict JSON (classification + evidence "
        "per invoice). <b>Chaser</b> (sequential, after Reconciler) resolves "
        "the approver, drafts via draft_reply, hands back "
        "approver / resolution / draft - never sends.",
    ),
    "10": (
        "What Memory stores between runs",
        "No long-term memory provider claimed in Round 1; Zep memory is "
        "stretch. Run state persists in TrueForge session/thread context; "
        "prior exception outcomes are not carried between runs - the next "
        "run starts fresh from the fixtures.",
    ),
    "11": (
        "What the final report shows",
        "Counts by classification (clean / qty_mismatch / price_variance / "
        "missing_gr / duplicate); table: invoice, PO, classification, "
        "evidence, recommended action, approval, action taken; plus drafts "
        "created (not sent), failures &amp; recoveries, approval audit "
        "trail. Actable in under 2 minutes.",
    ),
    "12": (
        "Top 3 failure modes and the agent's response",
        "1. <b>ERP timeout</b> - ERP-timeout injection verified live: "
        "retries, goods-receipt fallback, flagged in report "
        "(run 197.6s, 8/8); never release against an unverified PO.<br/>"
        "2. <b>Wrong approver / ambiguous exception</b> - hold that item, "
        "pause and escalate to the human, re-resolve approver from the "
        "directory; never chase the wrong person.<br/>"
        "3. <b>MCP / model failure (incl. free-tier timeout)</b> - halt that "
        "step only (root keeps the plan), re-run the single step or report "
        "blocked; ~7 min budget + retry; never fail silently, never fall "
        "back to an ungated send / payment.",
    ),
    "13": (
        "Data used",
        "100% synthetic fixtures, committed: 8 invoices, 6 POs, 520-row "
        "ledger, invoice emails, approver directory, chase threads, GR CSV, "
        "expected exceptions. No real data, no keys in repo (OpenRouter key "
        "via env var, server-side only); cloud path sends synthetic data "
        "to OpenRouter only.",
    ),
    "14": (
        "Framework and interface",
        "<b>@truefoundry/trueforge pinned exact 0.188.0</b> (never "
        "@latest). Interface: bundled TrueForge chat UI - visible plan, "
        "Allow/Deny buttons, final report. No custom UI / TS SDK in Round 1.",
    ),
}

c = canvas.Canvas(str(OUT), pagesize=A4)
c.setTitle("Code Relay 5.0 - Agent Card - Team IRIS")
c.setAuthor("Team IRIS")

y = H - 30
y = para(
    "CODE RELAY 5.0 &nbsp;|&nbsp; IIT BHUBANESWAR &nbsp;-&nbsp; WEB2 TRACK "
    "&middot; AI &amp; AUTOMATION",
    s_eye,
    M,
    y,
    CW,
)
y -= 4
y = para("AGENT CARD", s_title, M, y, CW)
y -= 2
y = para(
    "One page that explains your agent. Fill every field, keep it short "
    "and make sure it agrees with your deck.",
    s_sub,
    M,
    y,
    CW,
)
y -= 14

# header band: team / college / members
band_h = 46
c.setFillColor(LIGHT)
c.roundRect(M, y - band_h, CW, band_h, 6, stroke=0, fill=1)
c.setFillColor(NAVY)
col_w = [150, 110, CW - 150 - 110 - 24]
xs = [M + 12, M + 12 + col_w[0] + 4, M + 12 + col_w[0] + col_w[1] + 8]
para("TEAM NAME", s_head_lbl, xs[0], y - 8, col_w[0])
para("IRIS", s_head_val, xs[0], y - 20, col_w[0])
para("COLLEGE", s_head_lbl, xs[1], y - 8, col_w[1])
para("[TBD]", s_head_val, xs[1], y - 20, col_w[1])
para("TEAM MEMBERS", s_head_lbl, xs[2], y - 8, col_w[2])
para(
    "Siddhesh Kadlag (lead), Prachi Kale, Triveni Dange, Harshal Pawar",
    s_head_val_sm,
    xs[2],
    y - 20,
    col_w[2],
)
y -= band_h + 14


def T(n):
    """(number, TITLE) pair for field()/row()."""
    return (n, FIELDS[n][0].upper())


def B(n):
    return FIELDS[n][1]


def rule(y):
    c.setStrokeColor(RULE)
    c.setLineWidth(0.6)
    c.line(M, y + 5, W - M, y + 5)
    return y - 2


y = row(T("01"), B("01"), T("02"), B("02"), y)
y = row(T("03"), B("03"), T("04"), B("04"), y)
y = row(T("05"), B("05"), T("06"), B("06"), y)
y = rule(field(*T("07"), B("07"), M, y, CW) - 10)
y = row(T("08"), B("08"), T("09"), B("09"), y)
y = row(T("10"), B("10"), T("11"), B("11"), y)
y = rule(field(*T("12"), B("12"), M, y, CW) - 10)
y = row(T("13"), B("13"), T("14"), B("14"), y)

y -= 2
para(
    "Fill every field. One page only. Save as AgentCard_&lt;TeamName&gt;.pdf "
    "and upload it on Unstop with your deck. &nbsp;|&nbsp; @CODERELAY_IITBBS",
    s_foot,
    M,
    y,
    CW,
)
para("1", ParagraphStyle("pg", parent=s_foot, alignment=2), W - M - 20, y, 20)

assert y > 24, f"content overflow: y={y:.0f}pt (page bottom margin 24pt)"
c.showPage()
c.save()
print(f"wrote {OUT} ({OUT.stat().st_size} bytes), bottom y={y:.0f}pt")
