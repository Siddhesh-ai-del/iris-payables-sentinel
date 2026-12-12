#!/usr/bin/env python3
"""Build AgentCard_IRIS.pdf ON TOP of the official Code Relay 5.0 template.

The official template (3d73a6ff-ee36-4569-9540-05987e822e4c.pdf, repo root,
Canva/A4) is used as the live page: its branding, logos, boxes and footer
stay untouched. We only

  1. redact the template's per-field hint text (text layer only, images kept),
  2. paint white over the hint/dotted-line area inside each box, and
  3. typeset Team IRIS's answers into the boxes in Poppins ~8pt.

Box coordinates were measured from the template's background image
(left column x=39.9-287.3, right x=296.4-543.8; see BOX below).
The script asserts that no field overflows its box.

Content is trimmed to fit the official boxes (kept in FIELDS below) and
cross-checked against deck/CodeRelay5_IRIS_skeleton.pptx - see
consistency-checklist.md. Facts only.

Dependencies: pymupdf (`pip install pymupdf`); Poppins fonts vendored in
agentcard/fonts/ (SIL OFL, see fonts/OFL.txt).

Usage:
    python3 agentcard/build_agentcard.py [template.pdf] [output.pdf]
Defaults: template = <repo-root>/3d73a6ff-ee36-4569-9540-05987e822e4c.pdf
          output   = <repo-root>/AgentCard_IRIS.pdf
"""

import sys
from pathlib import Path

import pymupdf

REPO_ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(__file__).resolve().parent / "fonts"
TEMPLATE_DEFAULT = REPO_ROOT / "3d73a6ff-ee36-4569-9540-05987e822e4c.pdf"
OUT_DEFAULT = REPO_ROOT / "AgentCard_IRIS.pdf"

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else TEMPLATE_DEFAULT
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT_DEFAULT

FONTS = {
    "reg": ("Poppins-Regular", FONT_DIR / "Poppins-Regular.ttf"),
    "semi": ("Poppins-SemiBold", FONT_DIR / "Poppins-SemiBold.ttf"),
}

# Box geometry in template page points (top-origin), measured from the
# template background image borders.
BOX = {
    "01": (39.9, 219.8, 287.3, 265.0),
    "02": (296.4, 219.8, 543.8, 265.0),
    "03": (39.9, 273.9, 287.3, 319.7),
    "04": (296.4, 273.9, 543.8, 319.7),
    "05": (39.9, 328.5, 287.3, 401.3),
    "06": (296.4, 328.5, 543.8, 401.3),
    "07": (39.9, 410.1, 543.8, 492.9),
    "08": (39.9, 501.8, 287.3, 568.7),
    "09": (296.4, 501.8, 543.8, 568.7),
    "10": (39.9, 577.5, 287.3, 638.0),
    "11": (296.4, 577.5, 543.8, 638.0),
    "12": (39.9, 647.4, 543.8, 729.7),
    "13": (39.9, 739.1, 287.3, 783.7),
    "14": (296.4, 739.1, 543.8, 783.7),
}
# Official title/number bbox bottoms (from the template text spans).
TITLE_BOTTOM = {
    "01": 238.4,
    "02": 238.4,
    "03": 292.4,
    "04": 292.4,
    "05": 347.2,
    "06": 347.2,
    "07": 428.9,
    "08": 520.4,
    "09": 520.4,
    "10": 596.2,
    "11": 596.2,
    "12": 665.9,
    "13": 757.4,
    "14": 757.4,
}
TEXT_X = {"L": 47.2, "R": 303.8}
HEADER = {
    "team": ((39.9, 168.7, 180.2, 210.4), 47.2),
    "college": ((188.9, 168.7, 330.0, 210.4), 196.9),
    "members": ((339.2, 168.7, 543.8, 210.4), 346.5),
}
HEADER_LABEL_BOTTOM = 184.9
INK = (0.03, 0.09, 0.22)  # ~#071649, the template's title navy
FS = 8.0
LEADING = 10.2

R, S = "reg", "semi"
# Styled runs per field; text trimmed to fit the official boxes at ~8pt.
# Agrees with the deck (consistency-checklist.md). No capability is claimed
# that the running demo does not have.
FIELDS = {
    "01": [
        (S, "IRIS Payables Sentinel:"),
        (
            R,
            " checking bills before payment, wrong or duplicate. Our idea, Web2 AI sub-track.",
        ),
    ],
    "02": [
        (
            R,
            "Software checks bills against orders and delivery notes, not by hand, so a clerk pays only after tapping Allow.",
        )
    ],
    "03": [
        (
            R,
            'An accounts clerk types "Sweep today\'s bills" in chat. Eight made-up bills are waiting in the inbox.',
        )
    ],
    "04": [
        (
            R,
            "7 steps, 11+ checks, 3 data sources. Allow ~7 minutes (free system may queue); recorded: 186.4 seconds.",
        )
    ],
    "05": [
        (S, "Main model: "),
        (
            R,
            "OpenRouter, the online AI service (free, so no cost, but slow). nvidia/nemotron-3-ultra-550b-a55b:free got 8 of 8 bills right, twice. ",
        ),
        (S, "Backup: "),
        (R, "llama.cpp Nanbeige4.3 3B on our laptop for privacy."),
    ],
    "06": [
        (S, "Three linked systems:"),
        (
            R,
            " orders, inbox mail, delivery list. We read bills and orders, check deliveries, draft replies. Paying or sending stops for a human Allow: release_payment, send_email, send_chase.",
        ),
    ],
    "07": [
        (S, "1. Tool Approval (human must-have): "),
        (
            R,
            "at Step 6, a person taps Allow or Deny before pay/send. Without it, wrong bills get paid. ",
        ),
        (S, "2. Sub-Agents: "),
        (
            R,
            "checker and writer work apart, in turn. Without it, one shared note pile overflows and one failure stops all. ",
        ),
        (S, "3. MCP Tools & Skills: "),
        (
            R,
            "MCP, the standard tool plug, connects us to order, mail and delivery systems so we can read bills. Without it, we see nothing. ",
        ),
        (S, "4. Context Engineering: "),
        (
            R,
            "checker alone works through the 520-row bill list. Without it, the boss loses track of checked bills. ",
        ),
        (S, "Not claimed: "),
        (R, "memory (Zep), test computer (Daytona), stretch only."),
    ],
    "08": [
        (S, "Stop at Step 6, wait for Allow: "),
        (
            R,
            "erp.release_payment pays only matching bills. inbox.send_email/send_chase: only after Allow. Deny test in cloud: bill unpaid. Allow test on laptop: paid. Cloud Allow is not claimed: the free daily limit blocked it.",
        ),
    ],
    "09": [
        (S, "Root (boss): "),
        (R, "plans, asks, reports. "),
        (S, "Reconciler (checker): "),
        (
            R,
            "matches bill/order/delivery note; returns result + proof per bill in a fixed pass/fail format. ",
        ),
        (S, "Chaser (writer): "),
        (
            R,
            "finds approver in list, drafts follow-up note, never sends.",
        ),
    ],
    "10": [
        (
            R,
            "None claimed yet. A memory service (Zep) is a stretch goal. Each run starts fresh from the practice bills; past results are not carried over.",
        )
    ],
    "11": [
        (
            R,
            "Recorded run: 2 of 8 bills clean, 6 held (wrong counts/prices, missing deliveries, one duplicate), each with proof. One row per bill. Act in under 2 minutes.",
        )
    ],
    "12": [
        (S, "1. Order system stalls "),
        (
            R,
            "(tested live; the 197.6-second run still got 8 of 8): we retry, use the delivery list, and flag it in that bill's report row, shown in chat. Never pay unchecked bills. ",
        ),
        (S, "2. Wrong approver or unclear: "),
        (
            R,
            "stop that bill; chat asks the clerk to confirm the approver before any draft is made. Never chase the wrong person. ",
        ),
        (S, "3. Tool/AI failure: "),
        (
            R,
            "stop that step only, retry it, or the chat and report row say 'blocked' and why. The clerk always hears about it; we never pay/send without Allow.",
        ),
    ],
    "13": [
        (
            R,
            "100% practice data: 8 bills, 6 orders, 520-row list, emails, approver + delivery lists. No real data or keys.",
        )
    ],
    "14": [
        (S, "@truefoundry/trueforge 0.188.0 pinned exact "),
        (R, "(never @latest); bundled chat page: plan, Allow/Deny, report."),
    ],
}
HEADER_VALUES = {
    "team": [(S, "IRIS")],
    "college": [(S, "Late G. N. Sapkal College of Engineering, Nashik")],
    "members": [(R, "Siddhesh Kadlag, Prachi Kale, Triveni Dange, Harshal Pawar")],
}


def wrap_runs(runs, fonts, fontsize, max_w):
    """Greedy word wrap over styled runs -> lines of (style, word)."""
    tokens = [(style, w) for style, text in runs for w in text.split(" ") if w]
    lines, cur, cur_w = [], [], 0.0
    for style, word in tokens:
        ww = fonts[style].text_length(word, fontsize)
        sp = fonts[style].text_length(" ", fontsize) if cur else 0.0
        if cur and cur_w + sp + ww > max_w:
            lines.append(cur)
            cur, cur_w, sp = [], 0.0, 0.0
        if ww > max_w:  # hard-break a token longer than the line
            chunk = ""
            for ch in word:
                if chunk and fonts[style].text_length(chunk + ch, fontsize) > max_w:
                    lines.append([(style, chunk)])
                    chunk = ch
                else:
                    chunk += ch
            cur, cur_w = [(style, chunk)], fonts[style].text_length(chunk, fontsize)
            continue
        cur_w += sp
        cur.append((style, word))
        cur_w += ww
    if cur:
        lines.append(cur)
    return lines


def main():
    for _, path in FONTS.values():
        if not path.exists():
            raise SystemExit(
                f"missing font {path} (Poppins, SIL OFL - see agentcard/fonts/OFL.txt)"
            )
    if not SRC.exists():
        raise SystemExit(f"official template not found: {SRC}")

    doc = pymupdf.open(SRC)
    page = doc[0]
    fonts = {}
    for key, (name, path) in FONTS.items():
        fonts[key] = pymupdf.Font(fontfile=str(path))
        page.insert_font(fontname=name, fontfile=str(path))

    # 1) Redact only the template hint spans (Poppins-Medium ~5.9pt);
    #    keep the background image and all other text/graphics untouched.
    n_redact = 0
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                # Hint spans are 5.9pt inside the boxes (y > 160). The tighter
                # tolerance + y guard keep the 6.2pt "IN ASSOCIATION WITH"
                # header text (y ~52) from being redacted (round-1 review).
                if abs(span["size"] - 5.9) < 0.15 and span["bbox"][1] > 160:
                    r = pymupdf.Rect(span["bbox"])
                    r.x0 -= 2
                    r.x1 += 2
                    # No upward expansion: the TEAM MEMBERS label bbox
                    # overlaps its hint bbox by 0.3pt and must survive.
                    r.y0 += 0.8
                    r.y1 += 1
                    page.add_redact_annot(r)
                    n_redact += 1
    page.apply_redactions(
        images=pymupdf.PDF_REDACT_IMAGE_NONE,
        graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
        text=pymupdf.PDF_REDACT_TEXT_REMOVE,
    )
    print(f"redacted {n_redact} template hint spans")

    def cover_below(x0, x1, y_top, y_bottom):
        page.draw_rect(
            pymupdf.Rect(x0 + 2, y_top, x1 - 2, y_bottom - 1.5),
            color=(1, 1, 1),
            fill=(1, 1, 1),
            overlay=True,
        )

    def draw_block(runs, x, first_baseline, max_w, fontsize, leading):
        lines = wrap_runs(runs, fonts, fontsize, max_w)
        writer = pymupdf.TextWriter(page.rect)
        y = first_baseline
        for line in lines:
            cx = x
            for style, word in line:
                writer.append(pymupdf.Point(cx, y), word + " ", fonts[style], fontsize)
                cx += fonts[style].text_length(word + " ", fontsize)
            y += leading
        writer.write_text(page, color=INK)
        return lines

    def check(label, n_lines, first_baseline, leading, box_bottom):
        last = first_baseline + (n_lines - 1) * leading + 2
        status = "OK" if last <= box_bottom - 3 else "OVERFLOW"
        print(
            f"  {label}: {n_lines} line(s), last~{last:.0f}pt vs box bottom {box_bottom:.0f}pt  {status}"
        )
        if status != "OK":
            raise SystemExit(
                f"field {label} overflows its box - trim its text in FIELDS"
            )

    # 2) Header boxes: cover below the label only, then write the value.
    for key, (box, tx) in HEADER.items():
        x0, _y0, x1, y1 = box
        cover_below(x0, x1, HEADER_LABEL_BOTTOM + 1, y1)
        fs = 11.0 if key == "team" else FS
        lines = draw_block(
            HEADER_VALUES[key], tx, HEADER_LABEL_BOTTOM + 10.5, (x1 - 7) - tx, fs, 10.0
        )
        check(key, len(lines), HEADER_LABEL_BOTTOM + 10.5, 10.0, y1)

    # 3) Fields 01-14: cover below the official title, then write the answer.
    for num, runs in FIELDS.items():
        x0, _y0, x1, y1 = BOX[num]
        tb = TITLE_BOTTOM[num]
        cover_below(x0, x1, tb + 1, y1)
        tx = TEXT_X["R"] if x0 > 200 else TEXT_X["L"]
        lines = draw_block(runs, tx, tb + 10.5, (x1 - 7) - tx, FS, LEADING)
        check(num, len(lines), tb + 10.5, LEADING, y1)

    assert doc.page_count == 1
    doc.set_metadata(
        {
            "title": "Code Relay 5.0 - Agent Card - Team IRIS",
            "author": "Team IRIS",
            "subject": "Official Agent Card template (Web2 Agentic AI & Automation), filled on template",
            "keywords": "Code Relay 5.0, Agent Card, IRIS",
        }
    )
    doc.save(OUT, garbage=3, deflate=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes), 1 page")


if __name__ == "__main__":
    main()
