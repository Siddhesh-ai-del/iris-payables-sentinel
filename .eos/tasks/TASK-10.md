---
id: TASK-10
title: Deck content: workflow diagram, architecture, capability map, failure drill, feasibility
assignee: eos-frontend-engineer
parallel: yes
dependencies: [TASK-04]
---

# TASK-10 — deck-content-slides

## Description
Fill the skeleton with the five required content items from plan §2: workflow diagram, architecture, capability map, failure drill, feasibility. Workflow: agent implements, user (guide) reviews at the M2/M3 checkpoint; runs parallel to the build per §8.

## Requirements
- Workflow slide: trigger → plan → ingest → match → triage → resolve → approval gate → report (§2.1).
- Architecture slide: T1–T3 mock MCP servers, 2 sub-agents + root, approval gate placement (§2.2–2.3).
- Capability map: exactly 4 core (Tool Approval, Sub-Agents, MCP Tools & Skills, Context Engineering) + 2 stretch (Memory, Sandbox) MARKED "stretch / not included" — never claim a capability absent from the running demo (H3/R09).
- Failure drill slide: 3 entries (required slide content).
- Feasibility slide: pinned `@truefoundry/trueforge@0.188.0`, keyless local Ollama via `http://localhost:11434/v1` + free-tier cloud fallback, 100% synthetic data, no keys.
- Include the Tool Approval "why" line: without it the agent would pay mismatched invoices and email vendors unreviewed; note the `@write`/`@destructive` unlabeled-tools caveat (literal names used instead).
- ≤10 slides total.
- User (guide) involvement: review/approve content accuracy vs the running demo before TASK-13 final export.

## Expected output
`deck/CodeRelay5_IRIS_content.pptx`

## Acceptance criteria
- [ ] All 5 required content items present as slides
- [ ] Capability map shows exactly 4 core + 2 labeled stretch/not-included
- [ ] Failure drill has 3 entries
- [ ] ≤10 slides; PPTX opens cleanly
- [ ] No claim asserts a capability not in the running demo
- [ ] User approved content accuracy

## Verification method
(to-be-run checks)
```
unzip -l deck/CodeRelay5_IRIS_content.pptx | grep -c "ppt/slides/slide[0-9]*\.xml"   # ≤10
python3 -c "from pptx import Presentation; p=Presentation('deck/CodeRelay5_IRIS_content.pptx'); print(len(p.slides))"   # ≤10
pdftotext <exported-pdf> - | grep -qi "stretch"   # exit 0 (after export; or grep the PPTX XML)
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
