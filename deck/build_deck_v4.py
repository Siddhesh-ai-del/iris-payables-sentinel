#!/usr/bin/env python3
"""Build deck/CodeRelay5_IRIS_skeleton.pptx (v4) from the official template.

Fresh copy pass: STE-flavored plain sentences, one takeaway heading per
content slide, real gate screenshot enlarged on slide 3, invoice boxes on
slide 2. Exactly 7 slides in template order. Template section titles,
layouts, logos, headers, footers and fonts stay. Idempotent: always
starts from the pristine template file.
"""

import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

SRC = "Code Relay 5.0.pptx"
OUT = "deck/CodeRelay5_IRIS_skeleton.pptx"
GATE_CROP = "/tmp/opencode/iris-gate-crop-v4.png"

NAVY = RGBColor(0x1C, 0x22, 0x38)
NAVY2 = RGBColor(0x30, 0x43, 0x6B)
CREAM = RGBColor(0xF7, 0xF2, 0xEC)
CRIMSON = RGBColor(0xA3, 0x12, 0x2A)
MAROON = RGBColor(0x6B, 0x0F, 0x25)
PINK = RGBColor(0xC0, 0x46, 0x6A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x16, 0x16, 0x16)
GREEN = RGBColor(0x1F, 0x7A, 0x3A)
BODY = "Calibri"
DISPLAY = "League Spartan"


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


def set_notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    if tf is not None:
        tf.text = text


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


def takeaway(text, size=19):
    return [(text, {"bold": True, "color": CRIMSON, "size": size})]


def bullet(text):
    return [("\u2022  " + text, {})]


def body_para(text, bold=False, size=14.5):
    return [(text, {"bold": bold, "size": size})]


def replace_body(slide, lines, top=None, height=None):
    """lines: list of (segments, size, space_after_pt)."""
    sh = guidance_shape(slide)
    if top is not None:
        sh.top = Inches(top)
    if height is not None:
        sh.height = Inches(height)
    clear_tf(sh.text_frame)
    for i, (segs, size, sa) in enumerate(lines):
        rich_para(sh.text_frame, segs, size=size, first=(i == 0), space_after=sa)
    return sh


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
    body_size=10,
    title_color=WHITE,
    body_color=WHITE,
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
    para(
        tf,
        title,
        size=title_size,
        bold=True,
        color=title_color,
        font=DISPLAY,
        first=True,
        space_after=3,
        align=align,
    )
    if body:
        para(tf, body, size=body_size, color=body_color, space_after=0, align=align)
    return shp


def add_arrow(slide, x, y, w, h, shape=MSO_SHAPE.RIGHT_ARROW, fill=CRIMSON):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_textbox(slide, x, y, w, h):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    clear_tf(tb.text_frame)
    tb.text_frame.margin_left = 0
    tb.text_frame.margin_right = 0
    tb.text_frame.margin_top = 0
    tb.text_frame.margin_bottom = 0
    return tb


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


def make_gate_crop():
    from PIL import Image

    for cand in (
        "/tmp/opencode/vid/disc8.png",
        "/tmp/opencode/vid/final5.png",
        "/tmp/opencode/vid/frame55.png",
    ):
        if os.path.exists(cand):
            im = Image.open(cand)
            crop = im.crop((272, 298, 1120, 480))
            crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
            crop.save(GATE_CROP)
            return cand
    raise RuntimeError("no gate screenshot source found")


prs = Presentation(SRC)
orig = list(prs.slides)
gate_src = make_gate_crop()

# ---------------- Slide 1: Title (template fields filled) ----------------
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
            font=DISPLAY,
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
s2 = orig[1]
replace_body(
    s2,
    [
        (takeaway("Clerks check each invoice by hand in three systems."), 19, 8),
        (
            body_para(
                "A finance clerk opens the inbox, the ERP, and the payment list. "
                "An ERP is the system that holds orders and payments. "
                "The clerk compares three papers for each invoice. "
                "A PO is a purchase order. "
                "A GR is a goods receipt. "
                "One mismatch blocks payment. "
                "Wrong papers can pay for goods that nobody received."
            ),
            14.5,
            0,
        ),
    ],
    top=2.38,
    height=1.55,
)

s2scale = add_textbox(s2, 0.6, 4.02, 12.13, 0.32)
rich_para(
    s2scale.text_frame,
    [
        (
            "Our test batch: 8 invoices, 6 planted mismatches. "
            "The matcher matched 8 of 8, twice.",
            {"bold": True, "size": 14},
        ),
    ],
    size=14,
    first=True,
    space_after=0,
)

# Row of 8 small boxes: 6 red held, 2 green clean. Third red box is INV-1043.
s2_labels = ["HELD", "CLEAN", None, "HELD", "HELD", "HELD", "CLEAN", "HELD"]
bx = 0.6
for i, lab in enumerate(s2_labels):
    fill = GREEN if lab == "CLEAN" else CRIMSON
    shp = s2.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(bx),
        Inches(4.48),
        Inches(1.38),
        Inches(0.72),
    )
    shp.adjustments[0] = 0.10
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    clear_tf(tf)
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.03)
    if lab is None:
        para(
            tf,
            "INV-1043",
            size=12,
            bold=True,
            color=WHITE,
            font=DISPLAY,
            first=True,
            space_after=1,
            align=PP_ALIGN.CENTER,
        )
        para(
            tf,
            "USD 100 gap",
            size=10.5,
            bold=True,
            color=WHITE,
            space_after=0,
            align=PP_ALIGN.CENTER,
        )
    else:
        para(
            tf,
            lab,
            size=12,
            bold=True,
            color=WHITE,
            font=DISPLAY,
            first=True,
            space_after=0,
            align=PP_ALIGN.CENTER,
        )
    bx += 1.38 + 0.155

s2legend = add_textbox(s2, 0.6, 5.28, 12.13, 0.26)
rich_para(
    s2legend.text_frame,
    [
        ("Red boxes: held for mismatch. Green boxes: clean.", {"size": 11.5}),
    ],
    size=11.5,
    first=True,
    space_after=0,
)

add_box(
    s2,
    0.6,
    5.62,
    12.13,
    0.66,
    "EXAMPLE",
    "INV-1043 billed USD 32 per unit. The PO price was USD 30. "
    "Extra charge: USD 100 on 50 units.",
    fill=CRIMSON,
    title_size=12,
    body_size=13,
)

# ---------------- Slide 3 (02): Product + workflow + gate photo ----------------
s3 = orig[2]
replace_body(
    s3,
    [
        (
            takeaway(
                "The agent checks every invoice, then stops for your Allow before payment.",
                size=18,
            ),
            18,
            6,
        ),
        (
            body_para(
                "The agent matches the invoice, the PO, and the GR. "
                "It drafts the chase, then waits for your Allow."
            ),
            14.5,
            5,
        ),
        (bullet("MCP is the link that connects the agent to tools."), 14.5, 4),
        (
            bullet(
                "Ungated means the agent acts without asking you. "
                "The agent never sends ungated."
            ),
            14.5,
            4,
        ),
        (
            bullet(
                "1-page report: reading takes under 2 minutes "
                "(timed run: 197.6s with retries)."
            ),
            14.5,
            0,
        ),
    ],
    top=2.34,
    height=1.62,
)

s3_steps = [
    ("STEP 0 \u00b7 TRIGGER", "You trigger the agent", NAVY2),
    ("STEP 1 \u00b7 PLAN", "MATCH: plan in chat", NAVY2),
    ("STEP 2 \u00b7 INGEST", "MATCH: inbox, ERP, sheet", NAVY2),
    ("STEP 3 \u00b7 MATCH", "MATCH: flag price gaps", NAVY2),
    ("STEP 4 \u00b7 TRIAGE", "DRAFT: approver found", PINK),
    ("STEP 5 \u00b7 RESOLVE", "DRAFT: chase draft ready", PINK),
    ("STEP 6 \u00b7 GATE", "APPROVE: waits for Allow", CRIMSON),
    ("STEP 7 \u00b7 REPORT", "APPROVE: one-page report", MAROON),
]
s3_pos = [
    (0.6, 3.98),
    (3.83, 3.98),
    (7.06, 3.98),
    (10.29, 3.98),
    (10.29, 4.56),
    (7.06, 4.56),
    (3.83, 4.56),
    (0.6, 4.56),
]
for (t, b, fill), (x0, y0) in zip(s3_steps, s3_pos):
    add_box(s3, x0, y0, 2.95, 0.50, t, b, fill=fill, title_size=10.5, body_size=10)
for ax in (3.58, 6.81, 10.04):
    add_arrow(s3, ax, 4.15, 0.22, 0.17)
add_arrow(s3, 12.07, 4.48, 0.20, 0.14, shape=MSO_SHAPE.DOWN_ARROW)
for ax in (10.04, 6.81, 3.58):
    add_arrow(s3, ax, 4.73, 0.22, 0.17, shape=MSO_SHAPE.LEFT_ARROW)

pic = s3.shapes.add_picture(GATE_CROP, Inches(3.17), Inches(5.10), Inches(7.00))
pic._element.nvPicPr.cNvPr.set(
    "descr", "Gate card from our test run. INV-1041 waits for your Allow decision."
)
s3cap = add_textbox(s3, 1.60, 6.63, 10.13, 0.24)
rich_para(
    s3cap.text_frame,
    [
        (
            "Actual gate from our test run: INV-1041 (USD 1,200) waits for your Allow. "
            "INV-1043 is also held (USD 100 gap).",
            {"bold": True, "size": 10.5},
        ),
    ],
    size=10.5,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

# ---------------- Slide 4 (03): Uniqueness + capability map ----------------
s4 = orig[3]
replace_body(
    s4,
    [
        (takeaway("The agent stops for your Allow before any payment moves."), 19, 7),
        (
            bullet("DevRev and Sierra reply and refund. They do not check invoices."),
            14.5,
            4,
        ),
        (
            bullet("ServiceNow and Glean fix IT and HR tickets. No payment gate."),
            14.5,
            4,
        ),
        (bullet("OpsAgent restarts services. It gives no finance approvals."), 14.5, 4),
        (
            bullet("Vs clerk/chatbot: the agent drafts, but cannot pay/send without Allow."),
            14.5,
            0,
        ),
    ],
    top=2.34,
    height=1.62,
)

s4kick = add_textbox(s4, 0.6, 4.02, 4.0, 0.26)
rich_para(
    s4kick.text_frame,
    [
        ("Capability map", {"bold": True, "color": CRIMSON, "size": 12}),
    ],
    size=12,
    first=True,
    space_after=0,
)
s4docs = add_textbox(s4, 8.73, 4.04, 4.0, 0.24)
rich_para(
    s4docs.text_frame,
    [
        ("Checked Dec 2026 product docs.", {"italic": True, "size": 11}),
    ],
    size=11,
    first=True,
    align=PP_ALIGN.RIGHT,
    space_after=0,
)

cap_rows = [
    ("Capability", "Where used", "Why the agent fails without it"),
    (
        "01 Tool Approval (compulsory)",
        "Step 6 gate blocks erp_release_payment and email sends.",
        "Ungated, we pay wrong invoices. Deny blocked payment. "
        "Allow released USD 1,200 in test.",
    ),
    (
        "02 Sub-Agents",
        "Matcher checks. Drafter drafts. Separate working memory.",
        "One shared memory fills up. Earlier decisions get lost.",
    ),
    (
        "04 Context Engineering",
        "Size guard stops the 520-row payment list. Retry uses 5 rows.",
        "The size guard blocks tool results that are too large. "
        "State gets lost without limits.",
    ),
    (
        "05 MCP Tools and Skills",
        "iris-mock servers: erp, inbox, sheet, localhost:8791. "
        "No custom Skill shipped in Round 1. "
        "A Skill is a reusable instruction pack. "
        "A sandbox is an isolated mini-computer.",
        "Without MCP links, the agent cannot open the test systems.",
    ),
]
gt4 = s4.shapes.add_table(
    len(cap_rows), 3, Inches(0.6), Inches(4.30), Inches(12.13), Inches(2.18)
)
tbl4 = gt4.table
tbl4.columns[0].width = Inches(2.55)
tbl4.columns[1].width = Inches(5.45)
tbl4.columns[2].width = Inches(4.13)
for r, h in enumerate((0.28, 0.44, 0.40, 0.50, 0.56)):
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
                size=10 if c == 0 else 10,
                bold=(c == 0),
                fill=WHITE if r % 2 else CREAM,
            )

s4notused = add_textbox(s4, 0.6, 6.54, 12.13, 0.24)
rich_para(
    s4notused.text_frame,
    [
        (
            "Not used in Round 1: 03 Memory \u00b7 06 Sandboxed Code Execution.",
            {"bold": True, "size": 11.5},
        ),
    ],
    size=11.5,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

# ---------------- Slide 5 (04): Architecture + drill + feasibility ----------------
s5 = orig[4]
for sh in s5.shapes:
    if sh.is_placeholder and sh.placeholder_format.idx == 105:
        sh.top = Inches(0.62)
        sh.height = Inches(0.35)
    elif sh.is_placeholder and sh.placeholder_format.idx == 106:
        sh.top = Inches(1.00)
        sh.height = Inches(0.70)
replace_body(
    s5,
    [
        (
            takeaway(
                "Free model, three test systems, fixed version: nothing sends ungated.",
                size=18,
            ),
            18,
            0,
        ),
    ],
    top=1.78,
    height=0.36,
)

s5kick = add_textbox(s5, 0.6, 2.20, 4.0, 0.24)
rich_para(
    s5kick.text_frame,
    [
        ("Architecture", {"bold": True, "color": CRIMSON, "size": 12}),
    ],
    size=12,
    first=True,
    space_after=0,
)

boxes = [
    (
        "MODEL",
        "nvidia/nemotron-3-ultra-550b-a55b:free on OpenRouter free. "
        "8/8 matched, twice. Fallback: Nanbeige4.3 3B on llama.cpp.",
        NAVY2,
        10,
    ),
    (
        "MCP TOOLS",
        "Three test systems: erp, inbox, sheet. Group: iris-mock on localhost:8791.",
        NAVY2,
        10,
    ),
    (
        "TRUEFORGE 0.188.0",
        "Pinned, never latest. Main agent, matcher, and drafter. "
        "Separate working memory. Gates inside.",
        MAROON,
        10,
    ),
    (
        "INTERFACE",
        "Bundled chat UI. Plan, Allow, Deny, and report live here.",
        NAVY2,
        10,
    ),
]
x = 0.6
for i, (t, b, fill, bsize) in enumerate(boxes):
    add_box(s5, x, 2.46, 2.82, 1.38, t, b, fill=fill, title_size=11, body_size=bsize)
    if i < 3:
        add_arrow(s5, x + 2.84, 2.98, 0.30, 0.24)
    x += 3.12

s5decl = add_textbox(s5, 0.6, 3.90, 12.13, 0.26)
rich_para(
    s5decl.text_frame,
    [
        (
            "Localhost only \u00b7 synthetic data only \u00b7 no keys in repo \u00b7 "
            "\u20b90 cost \u00b7 fresh-copy setup in 9 steps.",
            {"bold": True, "size": 12},
        ),
    ],
    size=12,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

s5sub1 = add_textbox(s5, 0.6, 4.20, 12.13, 0.24)
rich_para(
    s5sub1.text_frame,
    [
        ("04 \u00b7 Failure drill", {"bold": True, "color": CRIMSON, "size": 12}),
    ],
    size=12,
    first=True,
    space_after=0,
)

ff_rows = [
    ("Failure", "Our response", "What we never do"),
    (
        "ERP timeout",
        "6 timeouts, 6 retries, sheet fallback. 8 of 8 in 197.6s, flagged.",
        "Never pay on unverified papers.",
    ),
    (
        "Unclear mismatch",
        "Hold the invoice. Pass it to a human.",
        "Never guess the correction.",
    ),
    (
        "Tool failure",
        "Stop that step. Report the step as blocked.",
        "Every send waits for Allow.",
    ),
]
gtf = s5.shapes.add_table(
    len(ff_rows), 3, Inches(0.6), Inches(4.46), Inches(12.13), Inches(1.20)
)
tblf = gtf.table
tblf.columns[0].width = Inches(2.35)
tblf.columns[1].width = Inches(6.45)
tblf.columns[2].width = Inches(3.33)
for r, h in enumerate((0.28, 0.32, 0.28, 0.28)):
    tblf.rows[r].height = Inches(h)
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

s5sub2 = add_textbox(s5, 0.6, 5.74, 12.13, 0.24)
rich_para(
    s5sub2.text_frame,
    [
        ("05 \u00b7 Feasibility", {"bold": True, "color": CRIMSON, "size": 12}),
    ],
    size=12,
    first=True,
    space_after=0,
)

tb5 = add_textbox(s5, 0.6, 6.00, 12.13, 0.66)
feas = [
    ("Build first:  ", "the match, gate, and report loop. Then we record the demo."),
    ("Risks:  ", "we cover them with local fallback, fixed version, gate rehearsal."),
    (
        "Cost and next round:  ",
        "\u20b90 in Round 1. Round 2 runs Jan 15-17. Round 2 embeds our own UI (@truefoundry/trueforge-ui).",
    ),
]
for i, (a, b) in enumerate(feas):
    rich_para(
        tb5.text_frame,
        [(a, {"bold": True, "color": CRIMSON, "size": 12}), (b, {"size": 12})],
        size=12,
        first=(i == 0),
        space_after=3,
    )

# ---------------- Slide 6: Team, names only ----------------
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

s6foot = add_textbox(orig[5], 0.7, 6.40, 11.3, 0.28)
rich_para(
    s6foot.text_frame,
    [
        (
            "Code and test evidence: github.com/Siddhesh-ai-del/iris-payables-sentinel",
            {"bold": True, "size": 12},
        ),
    ],
    size=12,
    first=True,
    align=PP_ALIGN.CENTER,
    space_after=0,
)

# ---------------- Slide 7: Reach Out (template organizers kept) ----------------
# Merge the tracked runs on this one name so text extracts as plain text.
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
    "We are Team IRIS. The agent checks invoices and stops before payment.\n"
    "Track: TrueFoundry TrueForge own idea on accounts payable exceptions.",
    "Clerk opens inbox, ERP, and payment list for each invoice.\n"
    "INV-1043 gap is USD 100. Six of eight test invoices were held.",
    "Trigger, then seven steps. Step 6 gate holds payment and email.\n"
    "Gate screenshot shows INV-1041 waiting for Allow.",
    "DevRev and Sierra reply and refund. ServiceNow and Glean fix IT tickets.\n"
    "OpsAgent restarts services. None checks invoice, order, and delivery.",
    "Q1 Not a chatbot. Eight steps act across three test systems.\n"
    "Q2 Model fails or times out: we retry, use sheet fallback, flag retries. "
    "Unclear items go to a human.\n"
    "Q3 Why TrueForge UI: track requires TrueForge. Round 1 uses bundled chat UI. "
    "Round 2 wraps the embeddable UI, Jan 15-17. Cost stays \u20b90.",
    "Team IRIS names only. No contacts are invented here.\n"
    "Code and test evidence lives at the GitHub repo in the footer.",
    "Organizer contacts stay as the template shows.",
]
for s, note in zip(final, notes):
    set_notes(s, note)

prs.core_properties.title = "Code Relay 5.0 - Team IRIS: IRIS Payables Sentinel"
prs.core_properties.author = "Team IRIS"
prs.core_properties.subject = (
    "Round 1 idea submission deck (7 slides) from the official template"
)
prs.save(OUT)
print("saved", OUT, "slides:", len(list(prs.slides)), "gate_src:", gate_src)
