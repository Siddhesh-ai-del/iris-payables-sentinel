# COMPLIANCE CHECKLIST + STORY (Step 1 — before building)

## Compliance checklist (from ORIGINAL_RULES; verified again before final output)
- [x] Exactly 7 slides, official template order + section names, template layouts/logos/footers/fonts kept
- [x] Slide 2 (01 PROBLEM): problem, who faces it, frequency/loss — concrete example with numbers
- [x] Slide 3 (02 PRODUCT): one-sentence solution + workflow diagram trigger→report (5+ steps, 3 sources, GATE before irreversible actions)
- [x] Slide 4 (03 UNIQUE + capability map): what exists / where it falls short / what we do differently AND capability table (4 rows: where used + why agent fails without it; Tool Approval marked compulsory)
- [x] Slide 5 (04 TECH STACK): architecture (Model→Tools/Skills→TrueForge→Interface) + stack table + failure drill (3 failures + responses) + feasibility (build-first, risks, cost ₹0)
- [x] Declares: models+why (OpenRouter free primary, llama.cpp local fallback), tools (custom MCP ×3 + Exa optional), interface (TrueForge bundled chat UI), pinned 0.188.0, synthetic data, no keys in repo
- [x] NOT ACCEPTED triggers avoided: not a chatbot/RAG; agent acts + asks before irreversible step
- [x] PDF ≤10 MB, 7 pages; team names on slide 6; reach-out page present (slide 7)
- [x] No fabricated claims: every number traces to verified evidence (see below)

## Verified evidence available to cite (numbers with meaning)
- Classification accuracy: **8 of 8 invoices correct, twice** (cloud model, Reconciler) — `tests/output-task06/`
- Deterministic matcher: **8/8 vs ground truth** — `tests/match.test.js`
- Failure recovery: **6 injected ERP timeouts → 6 retries → goods-receipt fallback → finished 8/8 in 197.6s** — `tests/output-task07/`
- Approval gate: DENY → payment not executed (invoice stayed pending); ALLOW → released USD 1,200, mock batch — `reports/run-3.md`, video
- Large ledger: 520 rows / 341,634 bytes; 24,000-char guard blocked it, retry `limit 5` succeeded, no abort — `.hackathon/evidence/context-engineering.md`
- Demo video: 105s, real Allow click in TrueForge UI — `video/IRIS_demo.mp4`
- Concrete fixture example: INV-1043 billed USD 32 vs PO USD 30 (price variance); INV-1042 qty 120 vs ordered 100

## One-line story per slide (judge skim test)
1. Title: "IRIS Payables Sentinel — the agent that checks every invoice, then asks before paying."
2. Problem: "Clerks rebuild each invoice's truth by hand across inbox, ERP, and spreadsheet — one mismatch silently blocks or misdirects payment. (12 words max in bullets)"
3. Product: "We reconcile inbox, PO, and delivery in 8 steps, draft the chase, and stop for a human before money moves."
4. Unique: "Starter agents answer questions; none owns finance approvals with a hard stop before payment — and our 4 TrueForge capabilities each carry a step."
5. Tech: "One free cloud model, three mock systems over MCP, pinned TrueForge — failures retry or fall back, never send ungated."
6. Team: names only.
7. Reach out: template as-is.

## Conflict resolutions (priority: rules/template > judge clarity > elegance)
- Template slide titles stay ("01 PROBLEM STATEMENT" etc.); takeaway sentences become the prominent heading line inside each slide.
- Font: template's set sizes govern (Priority 1); cut words instead of shrinking. Reviewer scores readability honestly.
- "3-step visual" story rule vs required workflow: show the 8-step chain grouped into 3 phases (Match → Draft → Approve).
- Max 4 bullets / 12 words applies to body bullets; required tables (capability map, failure drill) keep template table text but trimmed.

## Final verification (2026-12-12, after round 3)
- [x] 7 slides exactly, template order/names/layouts/fonts; PDF 7 pp, 364 KB ≤10 MB
- [x] Workflow/Arch/Capability(01/02/04/05+not-used line)/Drill(3)/Feasibility present; declarations complete; synthetic only; no keys
- [x] Banned words 0, em dashes 0, tags 0
- Deviations recorded: table fonts 9.5–11pt (template priority); no custom Skill (declared); slide-7 instruction line removed (page kept per user ruling); team contacts absent (not invented)

RESULT: Checklist 100% on rules/template items. Judge review: REVISE after 3 rounds (pass conditions NOT met) — see changelog.md.
