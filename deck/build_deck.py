#!/usr/bin/env python3
"""Build deck/CodeRelay5_IRIS_skeleton.pptx from official template. Idempotent.
Exactly 7 slides = the official template pages only, in template order:
Title, Problem, Product, Uniqueness, Tech Stack, Team, Reach Out.
Copy follows the liked narrative in complete plain sentences, with the
approved fact updates only: cloud model primary, local fallback, verified
approval gate, verified ERP-timeout drill. The failure drill and feasibility
content are folded into the Tech Stack page (slide 5); the template
REACH OUT page is restored untouched as slide 7.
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


def replace_body(slide, lines, size=15, space_after=9):
    """Replace the 'Slide guidance (replace)' textbox contents."""
    for sh in slide.shapes:
        if sh.name == "Slide guidance (replace)":
            clear_tf(sh.text_frame)
            for i, segs in enumerate(lines):
                rich_para(
                    sh.text_frame,
                    segs,
                    size=size,
                    first=(i == 0),
                    space_after=space_after,
                )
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

# ---------------- Slide 3 (02): Product idea + compact workflow ----------------
s3body = replace_body(
    orig[2],
    [
        [
            (
                "IRIS Payables Sentinel reconciles invoices. It finds the correct approver. It stops for human approval before payment.",
                {"bold": True, "size": 13.5},
            )
        ],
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
    ],
    size=12,
    space_after=4,
)
s3body.top = Inches(2.32)
s3body.height = Inches(2.05)
# Compact 2-row workflow chain (snake): TRIGGER -> PLAN -> INGEST -> MATCH,
# then TRIAGE -> RESOLVE -> GATE (Step 6) -> REPORT, 2-4 word captions.
s3_steps = [
    ("TRIGGER", "Clerk requests sweep", NAVY2),
    ("STEP 1 · PLAN", "Visible plan written", NAVY2),
    ("STEP 2 · INGEST", "Inbox ERP sheet loaded", NAVY2),
    ("STEP 3 · MATCH", "3-way match flagged", NAVY2),
    ("STEP 4 · TRIAGE", "Approver found draft ready", NAVY2),
    ("STEP 5 · RESOLVE", "Decision proposed evidence attached", NAVY2),
    ("STEP 6 · GATE", "Human Allow or Deny", CRIMSON),
    ("STEP 7 · REPORT", "Audit trail delivered", MAROON),
]
s3_pos = [
    (0.6, 4.50),
    (3.83, 4.50),
    (7.06, 4.50),
    (10.29, 4.50),
    (10.29, 5.46),
    (7.06, 5.46),
    (3.83, 5.46),
    (0.6, 5.46),
]
for (t, b, fill), (bx, by) in zip(s3_steps, s3_pos):
    add_box(orig[2], bx, by, 2.95, 0.78, t, b, fill=fill, title_size=11, body_size=9.5)
for ax in (3.58, 6.81, 10.04):
    add_arrow(orig[2], ax, 4.79, 0.22, 0.2)
add_arrow(orig[2], 11.62, 5.28, 0.26, 0.18, shape=MSO_SHAPE.DOWN_ARROW)
for ax in (10.04, 6.81, 3.58):
    add_arrow(orig[2], ax, 5.75, 0.22, 0.2, shape=MSO_SHAPE.LEFT_ARROW)
s3foot = orig[2].shapes.add_textbox(
    Inches(0.6), Inches(6.32), Inches(12.13), Inches(0.3)
)
rich_para(
    s3foot.text_frame,
    [
        (
            "Reads and drafts run ungated; only irreversible actions pause at Step 6.",
            {"bold": True, "color": CRIMSON},
        )
    ],
    size=10.5,
    first=True,
    align=PP_ALIGN.CENTER,
)

# ---------------- Slide 4 (03): Uniqueness (condensed) + capability map ----------------
s4body = replace_body(
    orig[3],
    [
        [
            (
                "•  What already exists and falls short.  ",
                {"bold": True, "color": CRIMSON},
            ),
            (
                "Commercial and open-source products already do each starter job well. None of the four starter agents owns finance approvals. Neither a generic agent nor an ERP joins inbox, ERP, and sheet evidence into one gated payment decision or chases an exception to a controlled payment.",
                {},
            ),
        ],
        [
            ("•  What we do differently.  ", {"bold": True, "color": CRIMSON}),
            (
                "IRIS does one specific job: AP exception chasing. It joins inbox, ERP, and sheet evidence. Releasing payment cannot undo the action, so Tool Approval is load-bearing and the agent cannot finish without a human Allow. The audit trail proves which evidence supports the payment.",
                {},
            ),
        ],
    ],
    size=12.5,
    space_after=6,
)
s4body.top = Inches(2.35)
s4body.height = Inches(1.45)
cap_rows = [
    ("Capability", "How this agent uses it", "Why the agent fails without it"),
    (
        "01 Tool Approval compulsory",
        "Step 6 gates erp.release_payment, inbox.send_email and inbox.send_chase before they run. Allow and Deny were both verified: deny blocked release, allow released in the mock.",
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
]
gt4 = orig[3].shapes.add_table(
    len(cap_rows), 3, Inches(0.6), Inches(3.95), Inches(12.13), Inches(2.55)
)
tbl4 = gt4.table
tbl4.columns[0].width = Inches(2.9)
tbl4.columns[1].width = Inches(4.6)
tbl4.columns[2].width = Inches(4.63)
tbl4.rows[0].height = Inches(0.35)
tbl4.rows[1].height = Inches(0.75)
tbl4.rows[2].height = Inches(0.5)
tbl4.rows[3].height = Inches(0.45)
tbl4.rows[4].height = Inches(0.5)
for r, row in enumerate(cap_rows):
    for c, val in enumerate(row):
        if r == 0:
            style_cell(
                tbl4.cell(r, c), val, size=10.5, bold=True, color=WHITE, fill=NAVY
            )
        else:
            style_cell(
                tbl4.cell(r, c),
                val,
                size=10 if c == 0 else 9,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )

# ---------------- Slide 5 (04): Tech stack + Architecture + failure drill -------
# The failure drill and feasibility lines from the retired extra page are
# folded into this page below the stack table (compact 8pt block), so the
# deck stays at exactly the 7 template pages. To make room legibly the
# heading block moves up slightly and the boxes/table tighten a little.
replace_body(
    orig[4],
    [
        [
            (
                "Architecture: model to tools and skills via MCP to TrueForge 0.188.0 to the bundled chat interface.",
                {"bold": True, "size": 13.5},
            )
        ],
    ],
    size=13.5,
)
s5 = orig[4]
for sh in s5.shapes:
    if sh.is_placeholder and sh.placeholder_format.idx == 105:
        sh.top = Inches(0.62)
        sh.height = Inches(0.35)
    elif sh.is_placeholder and sh.placeholder_format.idx == 106:
        sh.top = Inches(1.02)
        sh.height = Inches(0.70)
    elif sh.name == "Slide guidance (replace)":
        # shrink guidance box to header line only, tucked under the title
        sh.top = Inches(1.82)
        sh.height = Inches(0.30)
# diagram row
boxes = [
    (
        "MODEL",
        "OpenRouter serves the primary model (nvidia/nemotron-3-ultra-550b-a55b:free, free tier) through a custom OpenAI-compatible provider. Local llama.cpp (Nanbeige4.3 3B) is the privacy/offline fallback. Measured 8/8 twice.",
        NAVY2,
    ),
    (
        "MCP TOOLS AND SKILLS",
        "Mock ERP, inbox and goods-receipt tools via MCP (Model Context Protocol). New tools extend this path; the agent is unchanged.",
        NAVY2,
    ),
    (
        "TRUEFORGE 0.188.0",
        "Root agent orchestrates Reconciler and Chaser sub-agents in isolated contexts. Tool Approval gates irreversible actions. Compaction limits root context.",
        MAROON,
    ),
    (
        "INTERFACE",
        "Bundled chat UI shows the plan, Allow/Deny controls and the final report. No custom frontend is built.",
        NAVY2,
    ),
]
x = 0.6
for i, (t, b, fill) in enumerate(boxes):
    add_box(s5, x, 2.20, 2.82, 1.12, t, b, fill=fill, title_size=11, body_size=8.5)
    if i < 3:
        add_arrow(s5, x + 2.84, 2.64, 0.3, 0.24)
    x += 3.12
# table below
rows_data = [
    (
        "Frontend",
        "TrueForge bundled chat UI has built-in Allow/Deny controls. No custom frontend is built.",
    ),
    (
        "Backend",
        "Pin TrueForge 0.188.0 exactly, never latest. Mock MCP over HTTP on localhost; no production database. Synthetic fixtures: ERP JSON, inbox JSON, goods-receipt CSV (100 percent synthetic).",
    ),
    (
        "Database / data",
        "No API key is committed to the repository; the cloud key lives only in local server settings.",
    ),
    (
        "AI model and reason",
        "Cloud free tier costs nothing; local fallback is free/private. Models chosen by measured tool-calling accuracy.",
    ),
    (
        "Deploy",
        "Round 1 localhost only; clean clone in 10 commands or fewer. Round 2: embeddable UI (@truefoundry/trueforge-ui) wrap.",
    ),
]
gt = s5.shapes.add_table(
    len(rows_data), 2, Inches(0.6), Inches(3.40), Inches(12.13), Inches(1.20)
)
tbl = gt.table
tbl.columns[0].width = Inches(2.2)
tbl.columns[1].width = Inches(9.93)
for r, h in enumerate((0.21, 0.36, 0.21, 0.21, 0.21)):
    tbl.rows[r].height = Inches(h)
for r, (a, b) in enumerate(rows_data):
    style_cell(tbl.cell(r, 0), a, size=10.5, bold=True, color=WHITE, fill=NAVY2)
    style_cell(tbl.cell(r, 1), b, size=10, fill=WHITE if r % 2 == 0 else WARM)
    for c in (0, 1):  # tighter padding so LibreOffice keeps the set row heights
        tbl.cell(r, c).margin_top = Inches(0.02)
        tbl.cell(r, c).margin_bottom = Inches(0.02)

# Compact failure drill (folded in from the retired extra page) + feasibility.
ff_rows = [
    ("Failure drill: most likely failure", "What the agent does", "What it never does"),
    (
        "ERP timeout during the run",
        "Verified live: six injected ERP timeouts, six retries, fallback to goods-receipt sheet, completed 8/8 in 197.6s; report flags failure/retry/source.",
        "Never release payment against an unverified purchase order.",
    ),
    (
        "Ambiguous exception or wrong approver",
        "Hold item, pause and escalate to human; re-resolve approver from directory.",
        "Never chase the wrong person; never guess a resolution.",
    ),
    (
        "MCP or model tool-call failure",
        "Stop only the failed step; root keeps plan; rerun that step or report it blocked.",
        "Never fail silently; never fall back to ungated send/payment.",
    ),
]
gtf = s5.shapes.add_table(
    len(ff_rows), 3, Inches(0.6), Inches(4.68), Inches(12.13), Inches(0.92)
)
tblf = gtf.table
tblf.columns[0].width = Inches(2.7)
tblf.columns[1].width = Inches(5.6)
tblf.columns[2].width = Inches(3.83)
tblf.rows[0].height = Inches(0.18)
for rr, rh in ((1, 0.32), (2, 0.21), (3, 0.21)):
    tblf.rows[rr].height = Inches(rh)
for r, row in enumerate(ff_rows):
    for c, val in enumerate(row):
        if r == 0:
            style_cell(
                tblf.cell(r, c), val, size=8, bold=True, color=WHITE, fill=CRIMSON
            )
        else:
            style_cell(
                tblf.cell(r, c),
                val,
                size=8,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )
        tblf.cell(r, c).margin_top = Inches(0.02)
        tblf.cell(r, c).margin_bottom = Inches(0.02)
tb = s5.shapes.add_textbox(Inches(0.6), Inches(5.70), Inches(12.13), Inches(0.62))
tf = tb.text_frame
clear_tf(tf)
feas = [
    (
        "Build sequence:  ",
        "Round 1 Dec 9-12: validate tool calling first, prove core loop (verified with injected ERP timeout), record deliverables/video, rehearse, submit by 21:00 Dec 12.",
    ),
    (
        "Risks and controls:  ",
        "Measure tool-calling accuracy early; local fallback covers cloud quota/connectivity; MCP over HTTP day one; pin 0.188.0 vs weekly upstream breaks; Allow/Deny verified.",
    ),
    (
        "Cost:  ",
        "Zero rupees in Round 1; free/local models on synthetic data; no API key in repo; localhost only.",
    ),
    (
        "Round 2 scope:  ",
        "30 hours Jan 15-17; Round 1 proves core loop first and guides Round 2 scope; local prototype needs no city rollout.",
    ),
]
for i, (a, b) in enumerate(feas):
    rich_para(
        tf,
        [(a, {"bold": True, "color": CRIMSON}), (b, {})],
        size=8,
        first=(i == 0),
        space_after=2,
    )

# Workflow (slide 3) and capability map (slide 4) are integrated above.

# ---------------- Slide 6 (orig 5): Team ----------------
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

# The template REACH OUT slide (orig[6]) is kept untouched (organizer
# contacts and the small INSTRUCTION line exactly as in the template; the
# instruction to remove it on submission is recorded in the speaker notes).
# Sole cosmetic fix: the template stores "Aarush Mahawar" as two runs with
# 2pt character tracking (spc=200), which makes LibreOffice/pdftotext
# extract it letter-spaced ("A a r u s h ...") unlike the other organizer
# names. Merge the runs and drop the tracking on this name only so it
# extracts as plain text; the visual difference is negligible.
for sh in orig[6].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "Aarush Mahawar":
        for p in sh.text_frame.paragraphs:
            runs = list(p.runs)
            if len(runs) > 1:
                runs[0].text = "Aarush Mahawar"
                for r in runs[1:]:
                    r._r.getparent().remove(r._r)
            for r in p.runs:
                r._r.get_or_add_rPr().set("spc", "0")
            end = p._p.find(qn("a:endParaRPr"))
            if end is not None:
                end.set("spc", "0")
        break

# ---------------- Final order: exactly the 7 template pages ----------------
# Title, problem, product+workflow, uniqueness+capability map,
# tech stack+failure drill+feasibility, team, reach out.
final = list(orig)
for i, s in enumerate(final, 1):
    if i > 1:  # title slide has no page number in the template
        slide_number(s, i)

# ---------------- Speaker notes: mapping (AC) ----------------
MAP = (
    "Slide mapping (exactly 7 slides, official template look): "
    "S1 title, team, domain and track; S2 01 problem; S3 02 product idea "
    "with compact workflow chain TRIGGER to REPORT (gate at Step 6, reads "
    "and drafts ungated); S4 03 uniqueness condensed to two blocks plus "
    "TrueForge capability map (Tool Approval compulsory with verified Allow "
    "and Deny, Sub-Agents, MCP Tools and Skills, Context Engineering); "
    "S5 04 tech stack and architecture MODEL to MCP TOOLS AND SKILLS to "
    "TRUEFORGE 0.188.0 to INTERFACE, with the failure drill mini-table and "
    "feasibility lines (build sequence, risks and controls, cost, Round 2 "
    "scope) folded in below the stack table; S6 team members; S7 template "
    "REACH OUT page kept untouched (organizer contacts as in the template). "
    "Template INSTRUCTION line on S7: you can remove this during submission "
    "(kept as in the template per user ruling).\n"
    "Copy follows the liked narrative in complete plain sentences, with these "
    "updated facts only: the cloud model is primary (OpenRouter, "
    "nvidia/nemotron-3-ultra-550b-a55b:free, free tier) and measured 8/8 "
    "exception accuracy twice; local llama.cpp Nanbeige4.3 3B is the fallback; "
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
    "Round 1 idea submission deck (7 slides) from the official template"
)
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
