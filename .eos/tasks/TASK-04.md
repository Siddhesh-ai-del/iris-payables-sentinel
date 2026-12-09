---
id: TASK-04
title: Deck skeleton from official PPTX (7 template slides mapped to required content 01-05)
assignee: eos-frontend-engineer
parallel: yes
dependencies: []
---

# TASK-04 — deck-skeleton

## Description
Skeleton from the official `Code Relay 5.0.pptx` template (risk R6: 7-slide template vs 5 required content items, ≤10 slides total). Workflow: agent implements, user (guide) reviews the skeleton at the M1 checkpoint; parallel with the build per §8.

## Requirements
- Start from the official template PPTX; preserve template branding/layout.
- Map the 7 template slides to required content items 01–05; reserve expansion slots up to ≤10 slides for workflow/architecture/capability-map/failure-drill/feasibility (filled by TASK-10).
- Placeholder text only where content comes later; mark placeholders TODO; introduce no demo claims yet (H3).
- Deck declares sub-track: own idea — AP exception resolution.
- User (guide) involvement: review/approve the skeleton (template fit, slide mapping) at the M1 checkpoint before content work starts.

## Expected output
- `deck/CodeRelay5_IRIS_skeleton.pptx`

## Acceptance criteria
- [x] Valid PPTX that opens, built from the official template
- [x] All 5 required content items mapped to slides (mapping in speaker notes)
- [x] Slide count ≤10
- [x] Zero unverified demo claims — placeholders explicitly marked TODO
- [ ] User approved the skeleton — pending guide review at M1 checkpoint (not yet recorded)

## Verification method
(to-be-run checks)
```
test -f deck/CodeRelay5_IRIS_skeleton.pptx   # exit 0
unzip -l deck/CodeRelay5_IRIS_skeleton.pptx | grep -c "ppt/slides/slide[0-9]*\.xml"   # ≤10
python3 -c "from pptx import Presentation; Presentation('deck/CodeRelay5_IRIS_skeleton.pptx'); print('opens OK')"   # prints opens OK (pip install python-pptx if missing)
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
implemented — pending user (guide) approval at M1 checkpoint. Skeleton built 2026-12-09 from official template (10 slides: title, 01 problem, 02 product, agent workflow, 03 uniqueness, 04 tech stack+architecture, TrueForge capability map, failure drill+feasibility, team, reach-out). Verification run: `test -f` exit 0; python-pptx opens OK; slide XML count = 10; LibreOffice→PDF→PNG render visually checked all 10 slides (layout fixes applied). Remaining [TBD]: final Ollama model, cloud-fallback terms, real-world frequency stat, team email/phone/year, college, Round-2 build scope/criteria, clean-clone setup verification (TASK-15).
