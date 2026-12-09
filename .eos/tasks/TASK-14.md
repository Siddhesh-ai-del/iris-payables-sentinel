---
id: TASK-14
title: AgentCard_IRIS.pdf final; field-by-field consistency vs deck
assignee: eos-frontend-engineer
parallel: yes
dependencies: [TASK-10]
---

# TASK-14 — agent-card-final-pdf

## Description
Produce the final 1-page `AgentCard_IRIS.pdf` from the official Agent Card template, cross-checked field-by-field against the deck (risk R9: the card must "agree with your deck"). Parallel to the build per §8.

## Requirements
- Official Agent Card template; exactly 1 page.
- Field-by-field consistency vs `deck/CodeRelay5_IRIS_content.pptx` recorded as a checklist (model, tools, interface, framework, data, capabilities).
- Field 10 (Memory): truthful — Zep not wired in Round 1 → label "stretch / not included" (if a prior-run-notes file is used instead, label it "not actually Memory").
- Model/tools/interface/framework match the deck: local Ollama (`http://localhost:11434/v1`) + free-tier cloud fallback; custom MCP T1–T3 (+Exa stretch only if actually shipped); TrueForge chat UI; `@truefoundry/trueforge` pinned 0.188.0.
- 100% synthetic data / no keys statement.
- User (guide) involvement: user approves the final card after the consistency checklist is filled.

## Expected output
`AgentCard_IRIS.pdf`, `.hackathon/evidence/agentcard-consistency-checklist.md`
(as delivered: checklist at `agentcard/consistency-checklist.md` — see Status)

## Acceptance criteria
- [x] PDF exactly 1 page
- [x] Consistency checklist complete: every field cross-referenced to the deck
- [x] Memory field truthful (stretch / not-included label)
- [x] Framework field shows pinned 0.188.0
- [ ] User approved the card

## Verification method
(to-be-run checks)
```
pdfinfo AgentCard_IRIS.pdf | grep -E "^Pages: *1"   # match
pdftotext AgentCard_IRIS.pdf - | grep -q "0.188.0"   # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -qi "synthetic"   # exit 0
test -s .hackathon/evidence/agentcard-consistency-checklist.md   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
implemented — awaiting user (guide) approval of the final card (AC above left unchecked)

Follow-up 2026-12-09 (TASK-07 evidence applied): Field 12 #1 now reads
"ERP-timeout injection verified live: retries, goods-receipt fallback,
flagged in report (run 197.6s, 8/8)" per `tests/output-task07/live-evidence.md`
attempt 2; Field 08 approval evidence made precise — DENY blocked release
(invoice unchanged, verified on cloud); ALLOW released on local-fallback
agent; cloud ALLOW run pending quota (shortened on card to fit 1 page).
Other two failure modes unchanged; 14 fields, 1 page, `[TBD]` college kept.

Generated `AgentCard_IRIS.pdf` (repo root, A4 portrait, 1 page, 6096 bytes after the
2026-12-09 TASK-07-evidence update) with
`agentcard/build_agentcard.py` (reportlab; rebuild: `python3 agentcard/build_agentcard.py`).
Template layout/fields 01–14 follow the official `3d73a6ff….pdf`; content was cross-checked
field-by-field against `deck/CodeRelay5_IRIS_skeleton.pptx` (python-pptx extraction),
`.hackathon/decisions/model-decision.md` cloud-pivot amendment, `.hackathon/plan.md` §2, and
`reports/latest.md` (run-1: 186.4s, 11 tool calls). Checklist: `agentcard/consistency-checklist.md`
(TASK-14 ownership this run = `AgentCard_IRIS.pdf` + `agentcard/` + this file, so the checklist
lives in `agentcard/` rather than the `.hackathon/evidence/` path named under Expected output).

Key honesty points on the card: Field 05 = OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free`
primary (8/8 twice) + Ollama `qwen2.5:7b` local fallback; Field 07 = exactly the 4 verified
capabilities (Tool Approval compulsory, Sub-Agents, MCP Tools & Skills, Context Engineering)
with Memory/Sandbox explicitly not claimed (stretch); Field 10 = no long-term memory provider
claimed, Zep is stretch, prior outcomes not carried between runs; Field 12#1 ERP-timeout
labeled verified live (197.6s, 8/8, TASK-07 attempt 2); Field 08 DENY/ALLOW evidence as
precise above. Header COLLEGE remains `[TBD]`
(same placeholder as deck S9) — replace before submission; team names are Siddhesh Kadlag
(lead), Prachi Kale, Triveni Dange, Harshal Pawar.

Verification (actual, 2026-12-09; updated for TASK-07-evidence rebuild):
```
pdfinfo AgentCard_IRIS.pdf | grep -E "^Pages: *1"     # Pages: 1, A4, 6096 bytes
pdftotext AgentCard_IRIS.pdf - | grep -q "0.188.0"     # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -qi "synthetic"  # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -q "ERP-timeout injection verified live"  # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -q "DENY blocked release"  # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -q "cloud ALLOW pending quota"  # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -qi "designed; live injection pending"  # no match
test -s agentcard/consistency-checklist.md            # exit 0
# fields 01-14 (count 14) + IRIS + all 4 member names + [TBD] present in extracted text
```

Follow-ups (unresolved):
1. User (guide) must approve the final card (AC unchecked by design).
2. Fill COLLEGE `[TBD]` on the card (and deck S9) once known — not fabricated here.
3. If `.hackathon/evidence/` copy of the checklist is still wanted, copy
   `agentcard/consistency-checklist.md` there in a task that owns that path.
4. Cloud ALLOW → `paid_released_mock` still pending OpenRouter quota reset
   (TASK-07 attempt 2 pause denied by probe bug; attempt 3 hit 429) — card
   claims only ALLOW on local fallback; do not upgrade without a rerun.
