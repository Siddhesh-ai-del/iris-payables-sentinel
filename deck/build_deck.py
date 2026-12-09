#!/usr/bin/env python3
"""Build deck/CodeRelay5_IRIS_skeleton.pptx from official template. Idempotent.
Content strictly from .hackathon/plan.md, recon files, model-decision amendment
(2026-12-09 cloud pivot), /tmp/opencode/cloudtest/report.md, docs/local-run-notes.md
and mock-mcp/README.md; unknowns marked [TBD]. TASK-10 content update;
TASK-13 update (TASK-07 live evidence, commit 3660155): ERP-timeout injection
verified live + precise Tool Approval wording (cloud ALLOW pending quota).
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

SRC = "Code Relay 5.0.pptx"
OUT = "deck/CodeRelay5_IRIS_skeleton.pptx"

NAVY = RGBColor(0x1C, 0x22, 0x38)
NAVY2 = RGBColor(0x30, 0x43, 0x6B)
CREAM = RGBColor(0xF7, 0xF2, 0xEC)
CRIMSON = RGBColor(0xA3, 0x12, 0x2A)
MAROON = RGBColor(0x6B, 0x0F, 0x25)
PINK = RGBColor(0xC0, 0x46, 0x6A)
GREY = RGBColor(0x5A, 0x5F, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
WARM = RGBColor(0xEF, 0xE6, 0xDA)
BODY = "Calibri"


def clear_tf(tf):
    tf.clear()
    tf.word_wrap = True


def para(
    tf,
    text,
    size=14,
    bold=False,
    color=NAVY,
    font=BODY,
    align=None,
    space_after=6,
    space_before=0,
    first=False,
    italic=False,
):
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    if align is not None:
        p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return p


def rich_para(tf, segments, size=14, space_after=6, first=False, align=None, line=None):
    """segments: list of (text, dict overrides)"""
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    if line:
        p.line_spacing = line
    for text, ov in segments:
        r = p.add_run()
        r.text = text
        r.font.name = ov.get("font", BODY)
        r.font.size = Pt(ov.get("size", size))
        r.font.bold = ov.get("bold", False)
        r.font.italic = ov.get("italic", False)
        r.font.color.rgb = ov.get("color", NAVY)
    return p


def set_notes(slide, text, donor=None):
    ns = slide.notes_slide
    if ns.notes_text_frame is None and donor is not None:
        # clone Notes Placeholder shape from a template slide that has one
        for sh in donor.notes_slide.shapes:
            if sh.is_placeholder and sh.placeholder_format.idx == 1:
                ns._element.spTree.append(copy.deepcopy(sh._element))
                break
    if ns.notes_text_frame is not None:
        ns.notes_text_frame.text = text


def slide_number(slide, n):
    for sh in slide.shapes:
        if sh.has_text_frame and "Slide Number" in sh.name:
            tf = sh.text_frame
            p = tf.paragraphs[0]
            align = p.alignment
            # template placeholders hold an auto-number <a:fld>; remove it so only our static run renders
            for fld in p._p.findall(qn("a:fld")):
                p._p.remove(fld)
            runs = p.runs
            if runs:
                runs[0].text = str(n)
                for r in runs[1:]:
                    r._r.getparent().remove(r._r)
            else:
                para(
                    tf,
                    str(n),
                    size=16,
                    bold=True,
                    color=CRIMSON,
                    first=True,
                    align=align,
                )
            return
    # new slides: add manual number bottom-right matching template style
    tb = slide.shapes.add_textbox(Inches(11.9), Inches(6.75), Inches(0.7), Inches(0.4))
    para(
        tb.text_frame,
        str(n),
        size=16,
        bold=True,
        color=CRIMSON,
        first=True,
        align=PP_ALIGN.RIGHT,
    )


def replace_body(slide, lines, size=15):
    """Replace the 'Slide guidance (replace)' textbox contents."""
    for sh in slide.shapes:
        if sh.name == "Slide guidance (replace)":
            clear_tf(sh.text_frame)
            for i, segs in enumerate(lines):
                rich_para(sh.text_frame, segs, size=size, first=(i == 0), space_after=9)
            return sh
    raise RuntimeError("guidance shape not found")


def add_box(
    slide,
    x,
    y,
    w,
    h,
    title,
    body,
    fill=NAVY2,
    title_size=12.5,
    body_size=10.5,
    title_color=WHITE,
    body_color=WHITE,
    number=None,
):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.adjustments[0] = 0.07
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    clear_tf(tf)
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.07)
    tf.margin_bottom = Inches(0.06)
    head = (f"{number}  " if number else "") + title
    para(
        tf,
        head,
        size=title_size,
        bold=True,
        color=title_color,
        font="League Spartan",
        first=True,
        space_after=3,
    )
    para(tf, body, size=body_size, color=body_color, space_after=0)
    return shp


def add_arrow(slide, x, y, w, h, shape=MSO_SHAPE.RIGHT_ARROW, fill=CRIMSON):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def style_cell(
    cell,
    text,
    size=11.5,
    bold=False,
    color=NAVY,
    fill=None,
    align=PP_ALIGN.LEFT,
    font=BODY,
    italic=False,
):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.09)
    cell.margin_right = Inches(0.09)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    tf = cell.text_frame
    clear_tf(tf)
    para(
        tf,
        text,
        size=size,
        bold=bold,
        color=color,
        font=font,
        first=True,
        space_after=0,
        align=align,
        italic=italic,
    )


def new_content_slide(prs, number_label, title, number_label_size=15):
    slide = prs.slides.add_slide(prs.slide_layouts[2])  # CR Content
    for sh in slide.shapes:
        if sh.is_placeholder and sh.placeholder_format.idx == 105:
            clear_tf(sh.text_frame)
            para(
                sh.text_frame,
                number_label,
                size=number_label_size,
                bold=True,
                color=CRIMSON,
                font="Big Shoulders Display",
                first=True,
                space_after=0,
            )
        elif sh.is_placeholder and sh.placeholder_format.idx == 106:
            clear_tf(sh.text_frame)
            para(
                sh.text_frame,
                title,
                size=40,
                bold=True,
                color=NAVY,
                font="Big Shoulders Display",
                first=True,
                space_after=0,
            )
    return slide


def notes_for(slide):
    try:
        return slide.notes_slide.notes_text_frame.text
    except Exception:
        return ""


prs = Presentation(SRC)
orig = list(prs.slides)  # 0 title,1 problem,2 product,3 unique,4 tech,5 team,6 reach

# ---------------- Slide 1: Title ----------------
s = orig[0]
for sh in s.shapes:
    if sh.name == "Idea title":
        clear_tf(sh.text_frame)
        para(
            sh.text_frame,
            "IRIS Payables Sentinel",
            size=27,
            bold=True,
            color=NAVY2,
            font="League Spartan",
            first=True,
            space_after=0,
        )
    elif sh.name == "TEAM NAME (REGISTERED) field":
        # para0 = label (keep), para1 = value
        ps = sh.text_frame.paragraphs
        if len(ps) < 2:
            para(sh.text_frame, "IRIS")
            ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if ps[1].runs else ps[1].add_run()
        r.text = "IRIS"
    elif sh.name == "DOMAIN field":
        ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if len(ps) > 1 and ps[1].runs else ps[1].add_run()
        r.text = "Agentic AI & Automation"
    elif sh.name == "TRACK field":
        ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if len(ps) > 1 and ps[1].runs else ps[1].add_run()
        r.text = "TrueFoundry TrueForge · Own idea: AP exception resolution"
        r.font.size = Pt(12.5)

# ---------------- Slide 2 (01): Problem ----------------
replace_body(
    orig[1],
    [
        [
            (
                "AP clerks chase invoice exceptions by hand — across inbox, ERP and spreadsheet — before anyone can safely pay.",
                {"bold": True, "size": 16},
            )
        ],
        [
            ("•  Who & how often:  ", {"bold": True}),
            (
                "accounts-payable / finance clerks sweeping each invoice batch. Real-world frequency stat: [TBD] — no external number claimed.",
                {},
            ),
        ],
        [
            ("•  What breaks:  ", {"bold": True}),
            (
                "invoice ↔ PO ↔ goods-receipt mismatches — quantity mismatch, price variance, missing goods receipt, duplicate invoice.",
                {},
            ),
        ],
        [
            ("•  Why it matters:  ", {"bold": True}),
            (
                "paying a mismatched invoice moves money on the wrong evidence; chasing the wrong approver stalls payment and vendor trust.",
                {},
            ),
        ],
        [
            ("•  Demo example (synthetic, labelled as such):  ", {"bold": True}),
            (
                "8 invoices · 6 POs · 520-row ledger in our synthetic fixture batch — the brief itself names “chasing approvals” as work nobody wants to do by hand.",
                {},
            ),
        ],
    ],
    size=15,
)

# ---------------- Slide 3 (02): Product idea ----------------
replace_body(
    orig[2],
    [
        [
            (
                "IRIS Payables Sentinel — an agent that reconciles invoices, chases the right approver, and pauses for human approval before releasing payment.",
                {"bold": True, "size": 16},
            )
        ],
        [("Main features", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  3-way match + exception classification (Reconciler sub-agent) — cloud model verified 8/8 twice, incl. evidence",
                {},
            )
        ],
        [
            (
                "•  Sequential Reconciler→Chaser chaining with real data; approver resolved, chase drafted per exception — never auto-sent",
                {},
            )
        ],
        [
            (
                "•  Human Tool Approval gate before money moves or a vendor is emailed — Allow and Deny both verified to gate payment release (deny → no execution; allow → released in mock)",
                {},
            )
        ],
        [
            (
                "•  Final report (target <2-min read): exceptions, evidence, actions taken/blocked, approval audit trail",
                {},
            )
        ],
        [("How a user runs it", {"bold": True, "color": CRIMSON})],
        [
            (
                "1 Clerk: “Sweep today’s AP exceptions”  →  2 Agent plans & ingests 3 sources  →  3 Match & triage  →  4 You Allow / Deny gated actions  →  5 Read the report.   ",
                {},
            ),
            ("Full diagram: next slide.", {"italic": True}),
        ],
    ],
    size=14.5,
)

# ---------------- Slide 4 (03): Uniqueness ----------------
replace_body(
    orig[3],
    [
        [("What already exists", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  The track’s 4 starter agents (support, helpdesk, incident, data-analyst) already have mature commercial + open-source implementations — a category pitch reads crowded to judges.",
                {},
            )
        ],
        [("Where they fall short for this job", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  None of the 4 starter cards owns finance approvals — yet the brief names “chasing approvals” as by-hand work. Generic agents answer questions; ERP records invoices. Neither chases an exception across email + ERP + sheet to a gated payment.",
                {},
            )
        ],
        [("What we do differently", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  One specific job, not a category: AP exception chasing. The irreversible step (release payment) makes Tool Approval load-bearing — payment release cannot proceed without a human Allow.",
                {},
            )
        ],
        [
            (
                "•  Verified model accuracy where it counts: cloud Reconciler 8/8 twice incl. evidence (local qwen2.5:7b baseline 4/8 in the same cloud-test report) — not a category claim.",
                {},
            )
        ],
        [
            (
                "•  Failure is designed-in and verified live: ERP timeout → retry → fallback to goods-receipt sheet → flagged in report (6 timeouts → 6 retries → fallback; run completed 8/8 in 197.6s).",
                {},
            )
        ],
    ],
    size=14.5,
)

# ---------------- Slide 5 (04): Tech stack + Architecture ----------------
replace_body(
    orig[4],
    [
        [
            (
                "Architecture:  Model (cloud primary / local fallback)  →  Tools / Skills (MCP)  →  TrueForge 0.188.0 layers  →  Interface (chat UI)",
                {"bold": True, "size": 15},
            )
        ],
    ],
    size=15,
)
s5 = orig[4]
# shrink guidance box to header line only
for sh in s5.shapes:
    if sh.name == "Slide guidance (replace)":
        sh.height = Inches(0.45)
# diagram row
boxes = [
    (
        "MODEL",
        "PRIMARY OpenRouter cloud nvidia/nemotron-3-ultra-550b-a55b:free via TrueForge custom provider (openrouter), free tier. FALLBACK Ollama qwen2.5:7b (ollama-local) — privacy/offline.",
        NAVY2,
    ),
    (
        "TOOLS / SKILLS · MCP",
        "Custom mock MCP over HTTP: mock ERP · mock inbox · goods-receipt sheet (localhost). Exa optional. Custom Skill: not claimed unless shipped.",
        NAVY2,
    ),
    (
        "TRUEFORGE 0.188.0",
        "Root orchestration · Sub-Agents Reconciler + Chaser via create_sub_agent, isolated contexts · Tool Approval (literal names) · Context Engineering / compaction.",
        MAROON,
    ),
    (
        "INTERFACE",
        "Bundled TrueForge chat UI — visible plan, Allow/Deny buttons (deny → no execution; allow → released in mock), final report. No custom UI / TS SDK in Round 1.",
        NAVY2,
    ),
]
x = 0.6
for i, (t, b, fill) in enumerate(boxes):
    add_box(s5, x, 2.95, 2.82, 1.45, t, b, fill=fill, title_size=12, body_size=10)
    if i < 3:
        add_arrow(s5, x + 2.84, 3.55, 0.3, 0.26)
    x += 3.12
# table below
rows_data = [
    (
        "Frontend",
        "TrueForge bundled chat UI (approval Allow/Deny built in) — no custom frontend in Round 1.",
    ),
    (
        "Backend",
        "TrueForge pinned to exact 0.188.0 (never @latest) · mock MCP servers over HTTP on localhost.",
    ),
    (
        "Database / data",
        "No production DB in Round 1: synthetic fixtures committed (8 invoices, 6 POs, 520-row ledger, GR CSV). 100% synthetic · no keys in repo.",
    ),
    (
        "AI / model — why",
        "Cloud primary justified by verified Reconciler 8/8 twice incl. evidence, sequential chaining, drafts per exception. Limit: free-tier latency — full sweep needs ~7 min (≥420s) + retry. Free-tier daily quota can interrupt long demos; local fallback agent covers this.",
    ),
    (
        "Deploy",
        "All localhost · ₹0 · pinned TrueForge 0.188.0. Build Dec 9–12; submission target Dec 12 21:00 IST. Clean-clone drill pending TASK-15 — not claimed yet.",
    ),
]
gt = s5.shapes.add_table(
    len(rows_data), 2, Inches(0.6), Inches(4.62), Inches(12.13), Inches(1.78)
)
tbl = gt.table
tbl.columns[0].width = Inches(2.2)
tbl.columns[1].width = Inches(9.93)
for r, (a, b) in enumerate(rows_data):
    style_cell(tbl.cell(r, 0), a, size=11.5, bold=True, color=WHITE, fill=NAVY2)
    style_cell(tbl.cell(r, 1), b, size=11.5, fill=WHITE if r % 2 == 0 else WARM)

# ---------------- New: Agent workflow ----------------
wf = new_content_slide(prs, "TRIGGER → REPORT", "AGENT WORKFLOW")
wf_steps = [
    # (number, title, body, fill) reading order snake: row1 L->R, row2 R->L
    (
        "TRIGGER",
        "AP clerk in chat: “Sweep today’s AP exceptions” (synthetic 8-invoice batch in mock inbox)",
        NAVY2,
    ),
    (
        "1 · PLAN",
        "Root agent builds a visible run plan — steps + which sub-agent/tool per step",
        NAVY2,
    ),
    (
        "2 · INGEST",
        "inbox.list_invoices() · erp.get_purchase_order() · sheet.get_goods_receipts() — 3 data sources",
        NAVY2,
    ),
    (
        "3 · MATCH",
        "Sub-agent A “Reconciler” (create_sub_agent): 3-way match → exceptions (qty / price / missing GR / duplicate); digests 520-row ledger in its own context — verified 8/8 twice incl. evidence",
        NAVY2,
    ),
    (
        "4 · TRIAGE",
        "Sub-agent B “Chaser”: sequential Reconciler→Chaser chaining with real data; resolves approver, DRAFTS chase per exception (send is gated) — 6/6 drafts, correct approvers in cloud test",
        NAVY2,
    ),
    (
        "5 · RESOLVE",
        "Root proposes per exception: approve-for-payment / hold / return-to-vendor — with evidence",
        NAVY2,
    ),
    (
        "6 · GATE",
        "▶ TOOL APPROVAL PAUSE — Allow and Deny both verified to gate payment release (deny → no execution; allow → released in mock)",
        CRIMSON,
    ),
    (
        "7 · REPORT",
        "Final report: exception table · evidence · actions taken/blocked · approval audit trail (<2 min read)",
        MAROON,
    ),
]
pos = [
    (0.6, 2.45),
    (3.83, 2.45),
    (7.06, 2.45),
    (10.29, 2.45),
    (10.29, 4.35),
    (7.06, 4.35),
    (3.83, 4.35),
    (0.6, 4.35),
]
BW, BH = 2.95, 1.45
for (title, body, fill), (bx, by) in zip(wf_steps, pos):
    add_box(wf, bx, by, BW, BH, title, body, fill=fill, title_size=12, body_size=10.5)
for ax, ay in [(3.58, 3.05), (6.81, 3.05), (10.04, 3.05)]:
    add_arrow(wf, ax, ay, 0.22, 0.24)
add_arrow(wf, 11.62, 3.93, 0.26, 0.4, shape=MSO_SHAPE.DOWN_ARROW)
for ax, ay in [(10.04, 4.95), (6.81, 4.95), (3.58, 4.95)]:
    add_arrow(wf, ax, ay, 0.22, 0.24, shape=MSO_SHAPE.LEFT_ARROW)
tb = wf.shapes.add_textbox(Inches(0.6), Inches(6.0), Inches(12.13), Inches(0.5))
rich_para(
    tb.text_frame,
    [
        (
            "Trigger → plan → ingest → match → triage → resolve → approval gate → report · 5+ steps · 7+ tool calls · 3 data sources · reads & drafts ungated.  ",
            {"bold": True},
        ),
        (
            "Cloud free-tier limit: full sweep needs ~7 min (≥420s) budget + smoke/retry.",
            {"italic": True},
        ),
    ],
    size=12.5,
    first=True,
    align=PP_ALIGN.CENTER,
)

# ---------------- New: Capability map ----------------
cap = new_content_slide(prs, "TRUEFORGE · P0 ×4", "TRUEFORGE CAPABILITY MAP")
cap_rows = [
    ("Capability", "Where it is used in this agent", "Why the agent fails without it"),
    (
        "01 · Tool Approval ★ compulsory",
        "Step-6 gates by literal tool name: erp.release_payment · inbox.send_email · inbox.send_chase — Allow and Deny both verified to gate payment release (deny → no execution; allow → released in mock)",
        "Without it the agent would pay mismatched invoices and email vendors unreviewed — no human ever sees it",
    ),
    (
        "02 · Sub-Agents",
        "Reconciler + Chaser via create_sub_agent, isolated contexts; sequential Reconciler→Chaser chaining verified with real data; failure isolation verified (root keeps plan)",
        "One context carries ledger + threads + plan → overflow; one failure kills the whole run, not one step",
    ),
    (
        "03 · MCP Tools & Skills",
        "Custom mock MCP over HTTP: mock ERP · mock inbox · goods-receipt sheet (localhost) — Exa optional",
        "No access to ERP / inbox / GR systems → the job is impossible, not merely degraded",
    ),
    (
        "04 · Context Engineering",
        "520-row ledger handled in Reconciler context — large-result offload / retry limit + compaction",
        "Large dump in root context → run state lost in compaction → garbled final report",
    ),
    (
        "05 Memory · 06 Sandbox — not claimed (stretch)",
        "Memory (Zep) · Sandboxed Code Execution (Daytona) · custom Skill",
        "not claimed (stretch): shown as stretch only; never claimed unless wired in the running demo",
    ),
]
gt = cap.shapes.add_table(
    len(cap_rows), 3, Inches(0.6), Inches(2.4), Inches(12.13), Inches(3.05)
)
tbl = gt.table
tbl.columns[0].width = Inches(2.9)
tbl.columns[1].width = Inches(4.6)
tbl.columns[2].width = Inches(4.63)
for r, row in enumerate(cap_rows):
    for c, val in enumerate(row):
        if r == 0:
            style_cell(tbl.cell(r, c), val, size=12, bold=True, color=WHITE, fill=NAVY)
        elif r == len(cap_rows) - 1:
            style_cell(
                tbl.cell(r, c),
                val,
                size=11.5,
                bold=(c == 0),
                color=GREY,
                fill=WARM,
                italic=(c > 0),
            )
        else:
            style_cell(
                tbl.cell(r, c),
                val,
                size=10.5 if (r == 1 and c == 1) else 11.5,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )
gb = cap.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.68), Inches(12.13), Inches(0.95)
)
gb.adjustments[0] = 0.08
gb.fill.solid()
gb.fill.fore_color.rgb = MAROON
gb.line.fill.background()
gb.shadow.inherit = False
tf = gb.text_frame
clear_tf(tf)
tf.margin_left = Inches(0.18)
tf.margin_right = Inches(0.18)
tf.margin_top = Inches(0.08)
para(
    tf,
    "Why Tool Approval is load-bearing — and the literal-name caveat:",
    size=12,
    bold=True,
    color=WHITE,
    first=True,
    space_after=2,
)
para(
    tf,
    "erp.release_payment · inbox.send_email · inbox.send_chase gated by literal name (not @write/@destructive — unlabeled tools would run unapproved). Reads & drafts ungated. Deny → no execution; allow → released in mock.",
    size=12,
    color=WHITE,
    space_after=0,
)

# ---------------- New: Failure drill + Feasibility ----------------
ff = new_content_slide(prs, "SAFETY · FEASIBILITY", "FAILURE DRILL · FEASIBILITY")
ff_rows = [
    ("Most likely failure", "What the agent does", "What it never does"),
    (
        "ERP timeout — injected failure #1 (verified live, TASK-07)",
        "ERP-timeout injection verified live: 6 injected timeouts → 6 retries → goods-receipt sheet fallback → run completed 8/8 in 197.6s; failure, retry and fallback flagged in the report.",
        "Release payment against an unverified PO",
    ),
    (
        "Wrong approver / ambiguous exception",
        "Hold that item + escalate to the human · pause · re-resolve approver from the directory",
        "Send a chase to the wrong person or guess a resolution",
    ),
    (
        "MCP / model failure",
        "Halt that step only, keep plan (failure isolation verified for sub-agents: root keeps plan) · re-run single step or report blocked; free-tier latency needs ~7 min budget + retry",
        "Fail silently, or fall back to an ungated send/payment",
    ),
]
gt = ff.shapes.add_table(
    len(ff_rows), 3, Inches(0.6), Inches(2.35), Inches(12.13), Inches(2.15)
)
tbl = gt.table
tbl.columns[0].width = Inches(3.1)
tbl.columns[1].width = Inches(4.7)
tbl.columns[2].width = Inches(4.33)
for r, row in enumerate(ff_rows):
    for c, val in enumerate(row):
        if r == 0:
            style_cell(
                tbl.cell(r, c), val, size=12, bold=True, color=WHITE, fill=CRIMSON
            )
        else:
            style_cell(
                tbl.cell(r, c),
                val,
                size=11.5,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )
tb = ff.shapes.add_textbox(Inches(0.6), Inches(4.68), Inches(12.13), Inches(1.95))
tf = tb.text_frame
clear_tf(tf)
feas = [
    (
        "Feasibility — build sequence Dec 9–12:  ",
        "M1 foundation/tool-calling → M2 core loop + failure recovery → M3 deliverables/video → M4 rehearsal; submission target Dec 12 21:00 IST.",
    ),
    (
        "Cost & stack:  ",
        "All localhost · ₹0 · TrueForge pinned 0.188.0 · 100% synthetic data · no keys in repo (OpenRouter key server-side only, via env var).",
    ),
    (
        "Honest limits:  ",
        "Free-tier latency — full sweep needs ~7 min (≥420s) budget + smoke/retry; free-tier daily quota can interrupt long demos; local fallback agent covers this. Synthetic data only: cloud path sends synthetic data to OpenRouter — no real data. Local Ollama qwen2.5:7b fallback kept for privacy/offline.",
    ),
    (
        "Risks owned:  ",
        "model fidelity → cloud primary verified 8/8 twice · MCP transport → HTTP mock from day 1 · weekly TrueForge breaks → pin 0.188.0 · approval timing → rehearse ×3.",
    ),
    (
        "30-hour Round 2:  ",
        "build/criteria [TBD — not published]. No Round-2 features claimed; promise only the proven P0 loop first.",
    ),
]
for i, (a, b) in enumerate(feas):
    rich_para(
        tf,
        [(a, {"bold": True, "color": CRIMSON}), (b, {})],
        size=11.5,
        first=(i == 0),
        space_after=4,
    )

# ---------------- Slide 9 (orig 6): Team ----------------
team_names = ["Siddhesh Kadlag", "Prachi Kale", "Triveni Dange", "Harshal Pawar"]
team_labels = ["TEAM LEAD", "MEMBER 1", "MEMBER 2 (OPTIONAL)", "MEMBER 3 (OPTIONAL)"]
detail_shapes = [sh for sh in orig[5].shapes if sh.name.endswith("details")]
for sh, name, label in zip(detail_shapes, team_names, team_labels):
    clear_tf(sh.text_frame)
    para(
        sh.text_frame,
        label,
        size=17,
        color=CRIMSON,
        font="Bebas Neue",
        first=True,
        space_after=4,
    )
    para(sh.text_frame, f"Name:  {name}", size=14, space_after=2)
    para(sh.text_frame, "Email:  [TBD]", size=14, space_after=2)
    para(sh.text_frame, "Phone: [TBD]        Year: [TBD]", size=14, space_after=0)
tb = orig[5].shapes.add_textbox(Inches(0.7), Inches(6.38), Inches(8), Inches(0.35))
para(
    tb.text_frame,
    "College: [TBD]",
    size=13,
    color=GREY,
    italic=True,
    first=True,
    space_after=0,
)

# Slide 10 (orig 7 Reach out): intentionally untouched — organiser contacts + instruction note stay.

# ---------------- Reorder to final 10 ----------------
final = [orig[0], orig[1], orig[2], wf, orig[3], orig[4], cap, ff, orig[5], orig[6]]
sldIdLst = prs.slides._sldIdLst
id_by_slide = {}
for sld in prs.slides:
    # map via element id attribute built by python-pptx: slide element r:id lookup done by order helper below
    pass
# Build mapping element -> slide object using _sldIdLst children order corresponds to prs.slides order at construction time.
# Current prs.slides order: orig0..6, wf, cap, ff  (new appended in creation order wf, cap, ff)
current = list(prs.slides)
elem_of = {id(s): el for s, el in zip(current, list(sldIdLst))}
for el in list(sldIdLst):
    sldIdLst.remove(el)
for s in final:
    sldIdLst.append(elem_of[id(s)])
for i, s in enumerate(final, 1):
    if i > 1:  # title slide has no page number in the template
        slide_number(s, i)

# ---------------- Speaker notes: mapping (AC) ----------------
MAP = (
    "Slide mapping — official template 01–05 + track-required content:\n"
    "S1 Title/team/domain/track · S2=01 Problem · S3=02 Product idea · S4=Agent workflow (track: trigger→plan→ingest→match→triage→resolve→approval gate→report) · "
    "S5=03 Uniqueness · S6=04 Tech stack + Architecture (track) · S7=TrueForge capability map — exactly 4 P0 + Memory/Sandbox not claimed (stretch) · "
    "S8=Failure drill (3 entries) + Feasibility (track) · S9=Team · S10=Reach out (instruction note on slide: remove before submission).\n"
    "Verified evidence (TASK-10 update): .hackathon/decisions/model-decision.md incl. Amendment 2026-12-09 cloud pivot — primary OpenRouter "
    "nvidia/nemotron-3-ultra-550b-a55b:free via TrueForge custom provider (openrouter), free tier, Reconciler 8/8 twice incl. evidence, sequential "
    "Reconciler→Chaser chaining with real data, drafts per exception; local fallback Ollama qwen2.5:7b (ollama-local) as iris-payables-sentinel-local-fallback "
    "(privacy/offline); /tmp/opencode/cloudtest/report.md (same results + ≥420s budget/retry, synthetic-data-only cloud condition); docs/local-run-notes.md; "
    "mock-mcp/README.md (custom mock MCP over HTTP: ERP/inbox/GR sheet, 520-row ledger, literal-name gating; Exa optional). "
    "Tool Approval gates erp.release_payment/inbox.send_email/inbox.send_chase by literal name. "
    "Tool Approval verified with both decisions: DENY blocked `erp.release_payment` (invoice unchanged); ALLOW released payment on the local-fallback agent. Cloud ALLOW run pending free-tier quota. "
    "On-slide short form used where space is tight: Allow and Deny both verified to gate payment release (deny → no execution; allow → released in mock). "
    "Failure drill: ERP-timeout injection verified live: 6 injected timeouts → 6 retries → goods-receipt sheet fallback → run completed 8/8 in 197.6s; failure, retry and fallback flagged in the report (TASK-07 attempt 2, reports/latest.md run 2). "
    "Honest limits: free-tier latency (~7 min/≥420s full sweep + smoke/retry); free-tier daily quota can interrupt long demos; local fallback agent covers this; synthetic data only (cloud sends synthetic data to OpenRouter; no real data, no keys in repo). "
    "Feasibility: all localhost, ₹0, pinned TrueForge 0.188.0, build Dec 9–12, submission target Dec 12 21:00 IST. "
    "[TBD] placeholders left deliberately: team email/phone/year, college, real-world frequency stat, Round-2 criteria — not fabricated. "
    "No claim asserts a capability absent from the running demo; Memory/Sandbox marked not claimed (stretch)."
)
for s in final:
    set_notes(s, MAP, donor=orig[1])
set_notes(
    final[8],
    MAP
    + "\nTeam contacts: names are real (IRIS); email/phone/year/college are [TBD] placeholders — not fabricated.",
)

prs.core_properties.title = (
    "Code Relay 5.0 — Team IRIS: IRIS Payables Sentinel (TASK-13 final)"
)
prs.core_properties.author = "Team IRIS"
prs.core_properties.subject = "Round 1 deck (10 slides) from official template; verified content per model-decision amendment 2026-12-09, cloud-test report, mock-mcp/README.md, and TASK-07 live evidence (commit 3660155)"
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
