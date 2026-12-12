#!/usr/bin/env python3
"""Build deck/CodeRelay5_IRIS_skeleton.pptx (judge draft v3) from the official template.

Exactly 7 slides in template order: Title, Problem, Product, Uniqueness,
Tech Stack, Team, Reach Out. Template section titles, layouts, logos and
fonts stay. Each content slide gets one takeaway sentence as the prominent
heading line below the section label, then short bullets or tables.
Idempotent: always starts from the pristine template file.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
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
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
WARM = RGBColor(0xEF, 0xE6, 0xDA)
BODY = "Calibri"
INK = RGBColor(0x16, 0x16, 0x16)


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


def rich_para(tf, segments, size=14, space_after=6, first=False, align=None):
    """segments: list of (text, dict overrides)"""
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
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
            for fld in p._p.findall(qn("a:fld")):
                p._p.remove(fld)
            runs = p.runs
            if runs:
                runs[0].text = str(n)
                for r in runs[1:]:
                    r._r.getparent().remove(r._r)
            else:
                # narrow ring placeholders (team/reach slides) need CENTER,
                # the wide bottom-right placeholders need RIGHT
                algn = PP_ALIGN.CENTER if sh.width < Inches(0.75) else PP_ALIGN.RIGHT
                para(
                    tf,
                    str(n),
                    size=16,
                    bold=True,
                    color=CRIMSON,
                    first=True,
                    align=algn,
                )
            return


def guidance_shape(slide):
    for sh in slide.shapes:
        if sh.name == "Slide guidance (replace)":
            return sh
    raise RuntimeError("guidance shape not found")


def replace_body(slide, lines, size=16, space_after=8, top=None, height=None):
    """lines: list of paragraph segment lists. All bullets are one line each."""
    sh = guidance_shape(slide)
    if top is not None:
        sh.top = Inches(top)
    if height is not None:
        sh.height = Inches(height)
    clear_tf(sh.text_frame)
    for i, segs in enumerate(lines):
        rich_para(
            sh.text_frame, segs, size=size, first=(i == 0), space_after=space_after
        )
    return sh


def takeaway(text):
    return [(text, {"bold": True, "color": CRIMSON, "size": 19})]


def bullet(text):
    return [("\u2022  " + text, {})]


def add_box(
    slide,
    x,
    y,
    w,
    h,
    title,
    body,
    fill=NAVY2,
    title_size=11,
    body_size=9.5,
    title_color=WHITE,
    body_color=WHITE,
    number=None,
    align=None,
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
        align=align,
    )
    para(tf, body, size=body_size, color=body_color, space_after=0, align=align)
    return shp


def add_arrow(slide, x, y, w, h, shape=MSO_SHAPE.RIGHT_ARROW, fill=CRIMSON):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def style_cell(cell, text, size=10, bold=False, color=NAVY, fill=None):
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
    para(tf, text, size=size, bold=bold, color=color, first=True, space_after=0)


prs = Presentation(SRC)
orig = list(
    prs.slides
)  # 0 title, 1 problem, 2 product, 3 unique, 4 tech, 5 team, 6 reach

# ---------------- Slide 1: Title (template as-is, values filled) ----------------
s = orig[0]
for sh in s.shapes:
    if not sh.has_text_frame:
        continue
    if sh.name == "Idea title":
        clear_tf(sh.text_frame)
        para(
            sh.text_frame,
            "IRIS Payables Sentinel",
            size=30,
            bold=True,
            color=NAVY2,
            font="League Spartan",
            first=True,
            space_after=0,
        )
    elif sh.name == "TEAM NAME (REGISTERED) field":
        ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if len(ps) > 1 and ps[1].runs else ps[1].add_run()
        r.text = "IRIS"
    elif sh.name == "DOMAIN field":
        ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if len(ps) > 1 and ps[1].runs else ps[1].add_run()
        r.text = "Agentic AI & Automation"
        for rr in ps[1].runs:
            rr.font.color.rgb = INK
    elif sh.name == "TRACK field":
        ps = sh.text_frame.paragraphs
        r = ps[1].runs[0] if len(ps) > 1 and ps[1].runs else ps[1].add_run()
        r.text = "TrueFoundry TrueForge own idea: AP exception resolution"
        for rr in ps[1].runs:
            rr.font.color.rgb = INK

# ---------------- Slide 2 (01): Problem ----------------
replace_body(
    orig[1],
    [
        takeaway("Clerks rebuild every invoice by hand in three places."),
        bullet(
            "Accounts payable (AP) and finance clerks check invoices before payment."
        ),
        bullet("PO (purchase order) and GR (goods receipt) must match the invoice."),
        bullet("Wrong quantity, price, missing GR, or duplicate blocks payment."),
        bullet("Paying on wrong evidence (mismatched papers) buys goods not received."),
    ],
    size=16,
    space_after=10,
    top=2.38,
    height=2.05,
)
add_box(
    orig[1],
    0.6,
    4.58,
    12.13,
    0.62,
    "EXAMPLE",
    "INV-1043 billed USD 32; PO was USD 30. Payment held.",
    fill=CRIMSON,
    title_size=12,
    body_size=13,
    align=PP_ALIGN.LEFT,
)
s2scale = orig[1].shapes.add_textbox(
    Inches(0.6), Inches(5.32), Inches(12.13), Inches(0.88)
)
rich_para(
    s2scale.text_frame,
    [
        (
            "In our 8-invoice test batch, 6 of 8 were held for mismatch. "
            "INV-1043 alone: billed USD 2 more per unit \u00d7 50 units = USD 100 extra.",
            {"bold": True},
        )
    ],
    size=13,
    first=True,
    space_after=4,
)
rich_para(
    s2scale.text_frame,
    [("Synthetic test batch we created: 6 planted mismatches of 8.", {"bold": True})],
    size=13,
    space_after=0,
)

# ---------------- Slide 3 (02): Product idea + workflow ----------------
replace_body(
    orig[2],
    [
        takeaway(
            "We check every invoice in 7 steps after your trigger, then stop for you before paying."
        ),
        [
            (
                "IRIS matches invoice, PO, and GR, then waits for your Allow.",
                {"bold": True},
            )
        ],
        bullet("We run 3-way match (ERP: orders/payments system) and flag gaps."),
        bullet(
            "MCP (link to tools) brings inbox, ERP, sheet, ungated (no asking needed)."
        ),
        bullet(
            "We draft chase to approver list person; payment, email wait for Allow."
        ),
        bullet("1-page report: reading takes under 2 minutes (timed run: 197.6s with retries)."),
    ],
    size=16,
    space_after=7,
    top=2.32,
    height=2.12,
)
# Compact snake chain grouped in 3 phases. Each box body starts with its phase.
# Row 1 left to right: STEP 0 TRIGGER, STEP 1 PLAN, STEP 2 INGEST, STEP 3 MATCH.
# Row 2 right to left: STEP 4 TRIAGE, STEP 5 RESOLVE, STEP 6 GATE, STEP 7 REPORT.
s3_steps = [
    ("STEP 0 \u00b7 TRIGGER", "You ask for a check", NAVY2),
    ("STEP 1 \u00b7 PLAN", "MATCH: plan shown in chat", NAVY2),
    ("STEP 2 \u00b7 INGEST", "MATCH: inbox, ERP, sheet in", NAVY2),
    ("STEP 3 \u00b7 MATCH", "MATCH: flag 3-way gaps", NAVY2),
    ("STEP 4 \u00b7 TRIAGE", "DRAFT: approver found, draft ready", PINK),
    ("STEP 5 \u00b7 RESOLVE", "DRAFT: fix proposed, proof attached", PINK),
    (
        "STEP 6 \u00b7 GATE",
        "Gate holds INV-1041 (USD 1,200). INV-1043 held too (USD 100 gap).",
        CRIMSON,
    ),
    ("STEP 7 \u00b7 REPORT", "APPROVE: report in under 2 min", MAROON),
]
s3_pos = [
    (0.6, 4.52),
    (3.83, 4.52),
    (7.06, 4.52),
    (10.29, 4.52),
    (10.29, 5.34),
    (7.06, 5.34),
    (3.83, 5.34),
    (0.6, 5.34),
]
for (t, b, fill), (bx, by) in zip(s3_steps, s3_pos):
    add_box(
        orig[2], bx, by, 2.95, 0.70, t, b, fill=fill, title_size=10.5, body_size=9.5
    )
for ax in (3.58, 6.81, 10.04):
    add_arrow(orig[2], ax, 4.78, 0.22, 0.19)
add_arrow(orig[2], 11.62, 5.22, 0.26, 0.16, shape=MSO_SHAPE.DOWN_ARROW)
for ax in (10.04, 6.81, 3.58):
    add_arrow(orig[2], ax, 5.60, 0.22, 0.19, shape=MSO_SHAPE.LEFT_ARROW)
# Gate screenshot strip under the chain (fallback placement): the REPORT box
# (2.95 x 0.70 in) cannot hold a readable image plus caption without shrinking
# the step boxes or colliding with the template footer at y=6.72, so the
# cropped gate card sits under the chain instead. Caption goes under it.
from PIL import Image

_gate_src = Image.open("/tmp/opencode/vid/disc8.png")
_gate_crop = _gate_src.crop((425, 298, 1115, 518))
_gate_crop_path = "/tmp/opencode/iris-gate-crop.png"
_gate_crop.save(_gate_crop_path)
s3legend = orig[2].shapes.add_textbox(
    Inches(0.6), Inches(6.14), Inches(3.70), Inches(0.56)
)
rich_para(
    s3legend.text_frame,
    [
        (
            "MATCH = check \u00b7 DRAFT = ask the right person \u00b7 "
            "APPROVE = human decides before payment.",
            {"bold": True},
        )
    ],
    size=10,
    first=True,
    space_after=0,
)
orig[2].shapes.add_picture(
    _gate_crop_path, Inches(4.70), Inches(6.08), Inches(2.90), Inches(0.925)
)
s3caption = orig[2].shapes.add_textbox(
    Inches(3.55), Inches(7.09), Inches(5.35), Inches(0.28)
)
rich_para(
    s3caption.text_frame,
    [("Actual gate: INV-1041 held for your Allow decision.", {"bold": True})],
    size=10.5,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

# ---------------- Slide 4 (03): Uniqueness + capability map ----------------
replace_body(
    orig[3],
    [
        takeaway(
            "Starters answer questions; we own approvals and stop before payment."
        ),
        bullet(
            "Checked Dec 2026 product docs: DevRev, Sierra reply and refund, not invoice checks."
        ),
        bullet(
            "Helpdesk agents (ServiceNow, Glean): IT/HR tickets, no payment gate seen."
        ),
        bullet(
            "Incident agents (OpsAgent, open-source): restart services, no finance approvals seen."
        ),
        bullet(
            "Vs a clerk or chatbot: IRIS drafts the chase but cannot pay or send without your Allow."
        ),
    ],
    size=16,
    space_after=4,
    top=2.32,
    height=1.62,
)
cap_rows = [
    ("Capability", "Where used", "Why agent fails without it"),
    (
        "01 Tool Approval (compulsory)",
        "Step 6 gates erp.release_payment, inbox.send_email, inbox.send_chase. release_payment = pay this invoice. Deny blocked; Allow released USD 1,200.",
        "Ungated, we pay wrong invoices unseen.",
    ),
    (
        "02 Sub-Agents",
        "Reconciler (matcher) matches; Chaser (drafter) drafts. Separate working memory.",
        "If the 520-row payment list and all emails shared one memory, it would overflow and earlier decisions would be lost.",
    ),
    (
        "04 Context Engineering",
        "520-row payment list (ledger) too large for one message: guard blocked it, retry with 5 rows worked; run continued.",
        "Main agent fills up, state is lost, report garbles.",
    ),
    (
        "05 MCP Tools and Skills",
        "iris-mock servers: erp, inbox, sheet on localhost:8791. No custom Skill shipped yet (a Skill is a reusable instruction pack; it runs in a sandbox, an isolated mini-computer).",
        "Without these links the agent cannot open ERP, inbox, or sheet; the check cannot start.",
    ),
]
gt4 = orig[3].shapes.add_table(
    len(cap_rows), 3, Inches(0.6), Inches(4.04), Inches(12.13), Inches(2.36)
)
tbl4 = gt4.table
tbl4.columns[0].width = Inches(2.75)
tbl4.columns[1].width = Inches(4.85)
tbl4.columns[2].width = Inches(4.53)
for r, h in enumerate((0.26, 0.54, 0.40, 0.48, 0.68)):
    tbl4.rows[r].height = Inches(h)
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
                size=10 if c == 0 else 9.5,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )
s4notused = orig[3].shapes.add_textbox(
    Inches(0.6), Inches(6.46), Inches(12.13), Inches(0.24)
)
rich_para(
    s4notused.text_frame,
    [
        (
            "Not used in Round 1: 03 Memory \u00b7 06 Sandboxed Code Execution.",
            {"bold": True},
        )
    ],
    size=11,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

# ---------------- Slide 5 (04): Tech stack + failure drill + feasibility -------
replace_body(
    orig[4],
    [
        takeaway(
            "Free model, three test systems, fixed TrueForge: nothing sends ungated."
        )
    ],
    size=17,
    top=1.78,
    height=0.42,
)
s5 = orig[4]
for sh in s5.shapes:
    if sh.is_placeholder and sh.placeholder_format.idx == 105:
        sh.top = Inches(0.62)
        sh.height = Inches(0.35)
    elif sh.is_placeholder and sh.placeholder_format.idx == 106:
        sh.top = Inches(1.00)
        sh.height = Inches(0.72)

boxes = [
    (
        "MODEL",
        "nvidia/nemotron-3-ultra-550b-a55b:free (Nemotron 3 Ultra 550B, free via OpenRouter): "
        "8/8 matched, twice. Fallback: Nanbeige4.3 3B via llama.cpp, local.",
        NAVY2,
        10.5,
    ),
    (
        "MCP TOOLS",
        "Three test systems (fake ERP, inbox, sheet) via MCP.",
        NAVY2,
        10.0,
    ),
    (
        "TRUEFORGE 0.188.0",
        "Main agent, Reconciler and Chaser. Gates and size guard (blocks oversized tool results) inside.",
        MAROON,
        10.0,
    ),
    (
        "INTERFACE",
        "Bundled chat UI: plan, Allow/Deny, report.",
        NAVY2,
        10.0,
    ),
]
x = 0.6
for i, (t, b, fill, bsize) in enumerate(boxes):
    add_box(s5, x, 2.28, 2.82, 1.35, t, b, fill=fill, title_size=11, body_size=bsize)
    if i < 3:
        add_arrow(s5, x + 2.84, 2.84, 0.30, 0.24)
    x += 3.12

s5decl = s5.shapes.add_textbox(Inches(0.6), Inches(3.68), Inches(12.13), Inches(0.28))
rich_para(
    s5decl.text_frame,
    [
        (
            "Localhost only \u00b7 synthetic data only \u00b7 no keys in repo \u00b7 "
            "\u20b90 cost \u00b7 fresh-copy setup in 9 steps \u00b7 Round 2: embeddable UI wrap",
            {"bold": True},
        )
    ],
    size=12,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)
s5sub1 = s5.shapes.add_textbox(Inches(0.6), Inches(3.98), Inches(12.13), Inches(0.24))
rich_para(
    s5sub1.text_frame,
    [("04 \u00b7 Failure drill", {"bold": True, "color": CRIMSON})],
    size=12,
    first=True,
    space_after=0,
)

ff_rows = [
    ("Failure", "What we do", "What we never do"),
    (
        "ERP timeout",
        "6 test invoices timed out; retried each, fell back to delivery sheet, finished 8/8 in 197.6s; report flags retries.",
        "Never pay on unverified PO.",
    ),
    (
        "Unclear exception",
        "Item unclear: hold it, pass to a human, re-check approver list.",
        "Never guess or chase wrong person.",
    ),
    (
        "Model or MCP call fails",
        "Stop that step only; rerun it or report blocked.",
        "Never send ungated as fallback.",
    ),
]
gtf = s5.shapes.add_table(
    len(ff_rows), 3, Inches(0.6), Inches(4.24), Inches(12.13), Inches(1.32)
)
tblf = gtf.table
tblf.columns[0].width = Inches(2.6)
tblf.columns[1].width = Inches(6.2)
tblf.columns[2].width = Inches(3.33)
tblf.rows[0].height = Inches(0.28)
tblf.rows[1].height = Inches(0.52)
tblf.rows[2].height = Inches(0.26)
tblf.rows[3].height = Inches(0.26)
for r, row in enumerate(ff_rows):
    for c, val in enumerate(row):
        if r == 0:
            style_cell(
                tblf.cell(r, c), val, size=11, bold=True, color=WHITE, fill=CRIMSON
            )
        else:
            style_cell(
                tblf.cell(r, c),
                val,
                size=11,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )
        tblf.cell(r, c).margin_top = Inches(0.02)
        tblf.cell(r, c).margin_bottom = Inches(0.02)

s5sub2 = s5.shapes.add_textbox(Inches(0.6), Inches(5.60), Inches(12.13), Inches(0.24))
rich_para(
    s5sub2.text_frame,
    [("05 \u00b7 Feasibility", {"bold": True, "color": CRIMSON})],
    size=12,
    first=True,
    space_after=0,
)
tb = s5.shapes.add_textbox(Inches(0.6), Inches(5.86), Inches(12.13), Inches(0.86))
tf = tb.text_frame
clear_tf(tf)
feas = [
    (
        "Build first:  ",
        "core loop (match, gate, report), then video.",
    ),
    (
        "Risks:  ",
        "daily free limit covered by local fallback; fixed version 0.188.0 (never latest); rehearse gate.",
    ),
    (
        "Cost:  ",
        "\u20b90 in Round 1. Free or local models.",
    ),
    ("Round 2:  ", "Jan 15-17, 30 hours. Embeddable UI wrap."),
]
for i, (a, b) in enumerate(feas):
    rich_para(
        tf,
        [(a, {"bold": True, "color": CRIMSON}), (b, {})],
        size=11,
        first=(i == 0),
        space_after=2,
    )

# ---------------- Slide 6 (orig 5): Team, names only ----------------
team_names = ["Siddhesh Kadlag", "Prachi Kale", "Triveni Dange", "Harshal Pawar"]
team_labels = ["TEAM LEAD", "MEMBER 1", "MEMBER 2", "MEMBER 3"]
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

# ---------------- Slide 7 (orig 6): Reach Out, contacts kept ----------------
# Sole cosmetic fix (visual difference negligible): the template stores
# "Aarush Mahawar" as two runs with 2pt character tracking, which makes
# text extraction letter-spaced. Merge the runs and drop the tracking on
# this name only so it extracts as plain text.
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

# Clear the template submission instruction line; organizer contacts stay.
for sh in orig[6].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip().startswith("INSTRUCTION"):
        clear_tf(sh.text_frame)
        break

# ---------------- Order, page numbers, notes ----------------
final = list(orig)
for i, s in enumerate(final, 1):
    if i > 1:
        slide_number(s, i)

notes = [
    "We are IRIS. IRIS checks invoices, chases approvers, and pauses before payment.\n"
    "Track: TrueFoundry TrueForge own idea, AP exception resolution.",
    "You pay only when invoice, PO, and GR agree.\n"
    "Example INV-1043: USD 32 billed vs USD 30 on PO, so we hold payment. "
    "It billed USD 2 more per unit on 50 units, USD 100 extra. 6 of 8 test invoices were held.",
    "Trigger plus 7 steps in three phases: Match, Draft, Approve.\n"
    "Only the Step 6 gate can release payment or send email. "
    "INV-1041 payment (USD 1,200) was held at the gate, then released on Allow.",
    "Checked Dec 2026 product docs: DevRev and Sierra reply and refund; ServiceNow and Glean "
    "fix IT/HR tickets; OpsAgent restarts services. "
    "None checks invoice, order, and delivery or owns the payment gate.\n"
    "Our gate was verified both ways: Deny blocked, Allow released USD 1,200. "
    "Servers are iris-mock erp, inbox, sheet on localhost:8791. "
    "No custom Skill shipped yet; a Skill runs in a sandbox, an isolated mini-computer. "
    "Not used in Round 1: 03 Memory and 06 Sandboxed Code Execution.",
    "Q1 Not a chatbot: trigger plus 7 steps; video shows gated release of USD 1,200 after Allow.\n"
    "Q2 Model wrong or timeout: retry, then sheet fallback, flagged; unclear items hold and pass to a human; gate backstops sends.\n"
    "Q3 Why TrueForge UI: track requires TrueForge, declared. "
    "Deploy: Round 1 runs on localhost only. Round 2: embeddable UI (@truefoundry/trueforge-ui) wrap, Jan 15-17, 30 hours.\n"
    "Build first: core loop, then video. Risks covered: daily free limit by local fallback, fixed version 0.188.0 (never latest), rehearse the gate. "
    "Cost \u20b90 in Round 1.",
    "Team IRIS: Siddhesh Kadlag (lead), Prachi Kale, Triveni Dange, Harshal Pawar.",
    "Organizer contacts as in template.",
]
for s, note in zip(final, notes):
    set_notes(s, note, donor=orig[1])

prs.core_properties.title = "Code Relay 5.0 - Team IRIS: IRIS Payables Sentinel"
prs.core_properties.author = "Team IRIS"
prs.core_properties.subject = (
    "Round 1 idea submission deck (7 slides) from the official template"
)
prs.save(OUT)
print("saved", OUT, "slides:", len(list(prs.slides)))
