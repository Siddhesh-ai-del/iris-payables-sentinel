---
id: TASK-13
title: Deck final: proofread, PPTX->PDF, <=10 slides/<=10 MB
assignee: eos-frontend-engineer
parallel: yes
dependencies: [TASK-10]
---

# TASK-13 — deck-final-pdf

## Description
Final pass on the deck: proofread, polish diagrams, export PPTX→PDF ≤10 slides / ≤10 MB (prototype-tier deliverable). Parallel to the build per §8. Final truthfulness sweep is TASK-17 — do not introduce new demo claims here.

## Requirements
- Proofread all slides for typos and claim accuracy vs plan §2; mark anything unverified with TODO rather than asserting it.
- Diagrams legible at PDF size (workflow, architecture).
- Export final PDF from `deck/CodeRelay5_IRIS_content.pptx`.
- ≤10 slides, PDF ≤10 MB.
- User (guide) involvement: user approves the exported PDF before it enters the submission package.

## Expected output
`deck/CodeRelay5_IRIS.pdf`, updated `deck/CodeRelay5_IRIS_content.pptx`

## Acceptance criteria
- [x] PDF renders, ≤10 pages, ≤10 MB
- [x] Source PPTX ≤10 slides
- [x] Proofread sign-off: zero typos in required-content headings
- [ ] User approved the PDF (pending — user approval required before submission package)

## Verification method
(to-be-run checks)
```
pdfinfo deck/CodeRelay5_IRIS.pdf | grep -E "^Pages:"   # ≤10
stat -c %s deck/CodeRelay5_IRIS.pdf   # ≤10485760
unzip -l deck/CodeRelay5_IRIS_content.pptx | grep -c "ppt/slides/slide[0-9]*\.xml"   # ≤10
python3 -c "from pptx import Presentation; print(len(Presentation('deck/CodeRelay5_IRIS_content.pptx').slides))"   # ≤10
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
complete-pending-user-approval

TASK-13 rebuild executed 2026-12-09 (liked-narrative rebuild): `deck/build_deck.py`
copy rewritten to the liked deck (`/tmp/opencode/deckcmp/liked.txt`) in complete
plain sentences — no bracketed placeholders or internal tags on any slide. Only the
nine approved fact updates differ from the liked copy: cloud primary model with
measured 8/8 twice (slide 6 MODEL cell); no API key committed to the repository,
cloud key in local server settings, cloud free tier plus local fallback (slide 6
Database and AI rows); Allow and Deny both verified (slide 7 Tool Approval row);
verified-live ERP timeout drill — six injected timeouts, six retries, goods-receipt
sheet fallback, 8/8 in 197.6s (slides 5 and 8); local fallback covers cloud quota or
connectivity failures and verified approval pause (slide 8 risks and controls);
verified core loop with one injected ERP timeout (slide 8 build sequence); track
line as liked; team slide names only. Same official template, 10 slides, same shape
structure and chrome. Deck rebuilt (`deck/CodeRelay5_IRIS_skeleton.pptx`, 10 slides)
and exported to `deck/CodeRelay5_IRIS.pdf` via LibreOffice headless. Verified:
`pdfinfo` Pages=10, 375,695 bytes (≤10 MB); normalized `pdftotext -layout` diff vs
the liked text shows only the fact-update lines plus template-chrome/producer
artifacts (header separator dot retained per builder chrome; Bebas Neue case
extraction on slide 10); no bracketed placeholder text and no "Type here" in
extracted text; visual check of rendered slides 2–8 for overflow passed.
Remaining AC "User approved the PDF" is unchecked — pending user approval.
