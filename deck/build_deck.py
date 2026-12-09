#!/usr/bin/env python3
"""Build deck/CodeRelay5_IRIS_skeleton.pptx from official template. Idempotent.
Copy follows the liked narrative (/tmp/opencode/deckcmp/liked.txt) in complete
plain sentences, with the approved fact updates only: cloud model primary,
local fallback, verified approval gate, verified ERP-timeout drill.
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
        r.text = "TrueFoundry TrueForge own idea: AP exception resolution"
        r.font.size = Pt(12.5)

# ---------------- Slide 2 (01): Problem ----------------
replace_body(
    orig[1],
    [
        [
            (
                "Accounts payable clerks chase invoice exceptions by hand before anyone can pay safely. The work spans the inbox, the ERP, and a spreadsheet. No single system shows the full status.",
                {"bold": True, "size": 16},
            )
        ],
        [
            ("Who does the work.  ", {"bold": True}),
            (
                "Accounts payable and finance clerks sweep each invoice batch. Each clerk opens the same invoice in three separate places. Each place shows different data. The clerk must rebuild the full picture by hand.",
                {},
            ),
        ],
        [
            ("How the match blocks payment.  ", {"bold": True}),
            (
                "The 3-way match compares the invoice, the purchase order (PO), and the goods receipt. Any mismatch blocks safe payment until all three documents agree. Mismatches include quantity mismatch, price variance, missing goods receipt, and duplicate invoice.",
                {},
            ),
        ],
        [
            ("What the clerk must check.  ", {"bold": True}),
            (
                "The clerk must confirm quantity, price, delivery, and invoice uniqueness before payment. The clerk must also confirm the correct approver for each exception. Payment waits for that reply.",
                {},
            ),
        ],
        [
            ("Why it matters.  ", {"bold": True}),
            (
                "Paying on wrong evidence moves money on the wrong basis. The company may pay for goods it did not receive at the agreed price. Chasing the wrong approver stalls payment. Delays then damage vendor trust.",
                {},
            ),
        ],
        [
            ("Demo example.  ", {"bold": True}),
            (
                "Our synthetic fixture batch has 8 invoices, 6 POs, and a 500-row ledger. The brief names chasing approvals as work nobody wants to do by hand.",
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
                "IRIS Payables Sentinel reconciles invoices. It finds the correct approver. It stops for human approval before payment.",
                {"bold": True, "size": 16},
            )
        ],
        [("Main features", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  The Reconciler sub-agent runs the 3-way match on invoice, purchase order, and goods receipt. It flags price variance, quantity mismatch, a missing receipt, and a duplicate invoice. It classifies each exception.",
                {},
            )
        ],
        [
            (
                "•  The Chaser sub-agent resolves the approver from the directory. It drafts the chase and the resolution request from evidence. Staff review each draft before sending. The system never sends a draft automatically.",
                {},
            )
        ],
        [
            (
                "•  A human approval gate stops payment and vendor email until a person selects Allow or Deny. The chat UI shows amount, vendor, evidence, and action. Staff cannot recall a sent payment.",
                {},
            )
        ],
        [
            (
                "•  The final report takes under 2 minutes to read. It lists exceptions, evidence, actions taken, actions blocked, and the approval audit trail.",
                {},
            )
        ],
        [("How a user runs it", {"bold": True, "color": CRIMSON})],
        [
            (
                "1. The clerk requests a sweep of today’s AP exceptions. 2. The agent plans and loads three sources. 3. The agent matches and triages. 4. The user selects Allow or Deny. 5. The user reads the report. The next slide shows the diagram.",
                {},
            ),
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
                "•  The track gives four starter agents: support, helpdesk, incident, and data-analyst. Commercial and open-source products already do each job well. A category pitch fails screening because judges already know mature products in each category.",
                {},
            )
        ],
        [("Where they fall short for this job", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  None of the four agents owns finance approvals. The brief names chasing approvals as manual work. Generic agents answer questions. An ERP records invoices. Neither tool joins inbox, ERP, and sheet evidence into one gated payment decision. Neither tool chases an exception to a controlled payment.",
                {},
            )
        ],
        [("What we do differently", {"bold": True, "color": CRIMSON})],
        [
            (
                "•  IRIS does one specific job: AP exception chasing. It joins inbox, ERP, and sheet evidence. Releasing payment cannot undo the action. Tool Approval is therefore load-bearing. The agent cannot finish without a human Allow. The gate moves risk from automatic payment to human judgment. The audit trail shows each source, action, and human decision. It proves which evidence supports the payment.",
                {},
            )
        ],
        [
            (
                "•  The system injects an ERP timeout during the run. Verified live: the agent retries, falls back to the goods-receipt sheet, and flags the gap in the final report.",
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
                "Architecture: model to tools and skills via MCP to TrueForge 0.188.0 to the bundled chat interface.",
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
        "OpenRouter serves the primary model (nvidia/nemotron-3-ultra-550b-a55b:free, free tier) through a custom OpenAI-compatible provider in TrueForge. Local Ollama (qwen2.5:7b) is the fallback for privacy and offline use. The team measured 8/8 exception accuracy twice on the cloud model.",
        NAVY2,
    ),
    (
        "MCP TOOLS AND SKILLS",
        "Mock ERP, inbox, and goods-receipt tools connect through MCP (Model Context Protocol). New tools extend that path without changing the agent.",
        NAVY2,
    ),
    (
        "TRUEFORGE 0.188.0",
        "The root agent orchestrates the Reconciler and Chaser sub-agents in isolated contexts. Tool Approval gates irreversible actions. Compaction limits root context.",
        MAROON,
    ),
    (
        "INTERFACE",
        "The bundled chat UI shows the plan. It presents Allow and Deny controls. It delivers the final report. The team builds no custom frontend.",
        NAVY2,
    ),
]
x = 0.6
for i, (t, b, fill) in enumerate(boxes):
    add_box(s5, x, 2.95, 2.82, 1.58, t, b, fill=fill, title_size=12, body_size=9.5)
    if i < 3:
        add_arrow(s5, x + 2.84, 3.62, 0.3, 0.26)
    x += 3.12
# table below
rows_data = [
    (
        "Frontend",
        "The TrueForge bundled chat UI provides built-in Allow and Deny approval controls. The team builds no custom frontend.",
    ),
    (
        "Backend",
        "The team pins TrueForge to version 0.188.0 exactly, never the latest tag. Mock MCP servers run over HTTP on localhost. No production database runs. The team commits synthetic fixtures: ERP JSON, inbox JSON, and goods-receipt CSV. All data is 100 percent synthetic.",
    ),
    (
        "Database / data",
        "No API key is committed to the repository. The cloud key lives only in local server settings.",
    ),
    (
        "AI model and reason",
        "The cloud free tier costs nothing. The local fallback is free and private. Tests select models by measured tool-calling accuracy.",
    ),
    (
        "Deploy",
        "Round 1 runs on localhost only. A clean clone sets up the system in 10 commands or fewer.",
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
wf = new_content_slide(prs, "TRIGGER TO REPORT", "AGENT WORKFLOW")
wf_steps = [
    # (number, title, body, fill) reading order snake: row1 L->R, row2 R->L
    (
        "TRIGGER",
        "AP clerk types “Sweep today’s AP exceptions”. The synthetic mock inbox holds 8 invoices. The agent plans the run next.",
        NAVY2,
    ),
    (
        "STEP 1 PLAN",
        "The root agent writes a visible plan. It names each step and its sub-agent or tool. The visible plan lets humans follow every later step.",
        NAVY2,
    ),
    (
        "STEP 2 INGEST",
        "Root calls inbox.list_invoices(), erp.get_purchase_order() and sheet.get_goods_receipts(). Three sources stop single-source matches.",
        NAVY2,
    ),
    (
        "STEP 3 MATCH",
        "The Reconciler digests a 500-row ledger in its own context. It flags quantity mismatch, price variance, missing goods receipt, and duplicate invoice.",
        NAVY2,
    ),
    (
        "STEP 4 TRIAGE",
        "The Chaser classifies each exception by policy. It resolves the approver from the directory. It drafts a chase. The gated send prevents wrong sends.",
        NAVY2,
    ),
    (
        "STEP 5 RESOLVE",
        "The root proposes approve for payment, hold, or return to vendor per exception, with evidence. Evidence stops blind approval.",
        NAVY2,
    ),
    (
        "STEP 6 GATE",
        "Tool Approval pauses before irreversible actions. A human selects Allow or Deny in the chat UI. This blocks irreversible errors.",
        CRIMSON,
    ),
    (
        "STEP 7 REPORT",
        "The report shows the exception table, evidence, actions taken or blocked, and the approval audit trail. The team verifies decisions in under 2 minutes.",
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
            "7 steps, 7 or more tool calls, 3 data sources. Reads and drafts run ungated. Only irreversible actions pause at Step 6.",
            {"bold": True},
        ),
    ],
    size=12.5,
    first=True,
    align=PP_ALIGN.CENTER,
)

# ---------------- New: Capability map ----------------
cap = new_content_slide(prs, "FOUR CORE CAPABILITIES", "TRUEFORGE CAPABILITY MAP")
cap_rows = [
    ("Capability", "How this agent uses it", "Why the agent fails without it"),
    (
        "01 Tool Approval compulsory",
        "Step 6 gates erp.release_payment and inbox.send_email before they run. Allow and Deny were both verified: deny blocked release, allow released in the mock.",
        "Without this gate the agent releases payment on a mismatched invoice and no human sees the error.",
    ),
    (
        "02 Sub-Agents",
        "The Reconciler matches invoices and the Chaser triages and drafts in isolated contexts.",
        "A shared context with ledger and threads overflows and one failure kills the whole run.",
    ),
    (
        "03 MCP Tools and Skills",
        "Custom MCP connects the mock ERP, the mock inbox and the goods-receipt sheet.",
        "Without this access the agent cannot reach the systems and the job is impossible.",
    ),
    (
        "04 Context Engineering",
        "The Reconciler digests a 500-row ledger outside root context and compaction protects the root.",
        "If the dump fills the root context, compaction loses run state and the final report becomes garbled.",
    ),
    (
        "Future extension path",
        "Future work adds Memory with Zep free tier, Sandboxed Code Execution with Daytona and a custom Skill.",
        "Memory recalls prior runs. The sandbox runs code safely. A Skill packages a repeatable procedure.",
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
    "Three tools cannot run without human approval.",
    size=12,
    bold=True,
    color=WHITE,
    first=True,
    space_after=2,
)
para(
    tf,
    "The gate covers erp.release_payment, inbox.send_email and inbox.send_chase. List and get tools and drafts stay ungated.",
    size=12,
    color=WHITE,
    space_after=0,
)

# ---------------- New: Failure drill + Feasibility ----------------
ff = new_content_slide(prs, "SAFETY AND FEASIBILITY", "FAILURE DRILL AND FEASIBILITY")
ff_rows = [
    ("Most likely failure", "What the agent does", "What it never does"),
    (
        "ERP timeout during the run",
        "Verified live: six injected ERP timeouts, six retries, fallback to the goods-receipt sheet, run completed 8/8 in 197.6s. The report flags the failure, the retry and the fallback source.",
        "Never release payment against an unverified purchase order.",
    ),
    (
        "Ambiguous exception or wrong approver",
        "Hold the item and pause. Escalate to the human. Resolve the approver again from the directory.",
        "Never send a chase to the wrong person and never guess a resolution.",
    ),
    (
        "MCP or model tool-call failure",
        "Stop only the failed step. The root agent keeps the plan. Rerun that single step or report the action as blocked.",
        "Never fail silently and never fall back to an ungated send or payment.",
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
        "Build sequence:  ",
        "Round 1 runs Dec 9 to Dec 12. The team validates tool calling first. The team verified the core loop with one injected ERP timeout. The team records deliverables and video. The team rehearses and submits by 21:00 on Dec 12.",
    ),
    (
        "Risks and controls:  ",
        "The team measures model tool-calling accuracy early. The local fallback model covers cloud quota or connectivity failures. MCP transport runs over HTTP from day one. The team pins TrueForge to version 0.188.0 against weekly upstream breaks. The team verified the approval pause with both Allow and Deny.",
    ),
    (
        "Cost:  ",
        "Round 1 costs zero rupees. Local and free models run the agent on synthetic data. No API key enters the repository. All servers run on localhost.",
    ),
    (
        "Round 2 scope:  ",
        "Round 2 runs 30 hours from Jan 15 to Jan 17. The team proves the core loop in Round 1 first. Round 1 results then guide Round 2 scope. A local prototype needs no city rollout.",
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
    para(sh.text_frame, f"Name: {name}", size=14, space_after=0)

# Slide 10 (orig 7 Reach out): organiser contacts stay as template chrome;
# title and instruction line match the liked deck (no "!!", no instruction text).
for sh in orig[6].shapes:
    if not sh.has_text_frame:
        continue
    if sh.name == "Text 4":
        runs = [r for p in sh.text_frame.paragraphs for r in p.runs]
        if runs:
            runs[0].text = "REACH OUT TO US"
            for r in runs[1:]:
                r.text = ""
    elif sh.text_frame.text.strip().startswith("INSTRUCTION"):
        clear_tf(sh.text_frame)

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
    "Slide mapping — official template 01–05 plus track-required content: "
    "S1 title, team, domain and track; S2 problem; S3 product idea; "
    "S4 agent workflow from trigger to report; S5 uniqueness; "
    "S6 tech stack and architecture; S7 TrueForge capability map; "
    "S8 failure drill and feasibility; S9 team; S10 reach out.\n"
    "Copy follows the liked narrative in complete plain sentences, with these "
    "updated facts only: the cloud model is primary (OpenRouter, "
    "nvidia/nemotron-3-ultra-550b-a55b:free, free tier) and measured 8/8 "
    "exception accuracy twice; local Ollama qwen2.5:7b is the fallback; "
    "no API key is committed to the repository and the cloud key lives only "
    "in local server settings; Allow and Deny were both verified at the "
    "approval gate; six injected ERP timeouts produced six retries, a "
    "fallback to the goods-receipt sheet, and a completed 8/8 run in 197.6 seconds."
)
for s in final:
    set_notes(s, MAP, donor=orig[1])

prs.core_properties.title = "Code Relay 5.0 — Team IRIS: IRIS Payables Sentinel"
prs.core_properties.author = "Team IRIS"
prs.core_properties.subject = (
    "Round 1 idea submission deck (10 slides) from the official template"
)
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
