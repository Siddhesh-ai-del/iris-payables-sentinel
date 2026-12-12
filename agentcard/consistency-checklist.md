# Agent Card <-> deck consistency checklist (TASK-14)

Card: `AgentCard_IRIS.pdf` (built by `agentcard/build_agentcard.py` ON TOP of the official template PDF; hints redacted, answers typeset into its boxes)
Deck: `deck/CodeRelay5_IRIS_skeleton.pptx` (10 slides, text extracted with python-pptx)
Template: `3d73a6ff-ee36-4569-9540-05987e822e4c.pdf` (A4, 1 page, fields 01-14 via `pdftotext -layout`)
Other inputs: `.hackathon/decisions/model-decision.md` (incl. 2026-12-09 cloud-pivot amendment),
`.hackathon/plan.md` section 2, `reports/latest.md` (real run-1 evidence, read-only).

Note: TASK-14's "Expected output" names `.hackathon/evidence/agentcard-consistency-checklist.md`;
this checklist lives in `agentcard/` because TASK-14 ownership for this run is limited to
`AgentCard_IRIS.pdf`, `agentcard/`, and `.eos/tasks/TASK-14.md`.

| Card field | Card says (short) | Deck source | Agrees? |
|---|---|---|---|
| Header | TEAM NAME `IRIS`; COLLEGE `Late G. N. Sapkal College of Engineering, Nashik` (user-supplied 2026-12-12); members Siddhesh Kadlag, Prachi Kale, Triveni Dange, Harshal Pawar (no `(lead)` per user) | S1 TEAM NAME (REGISTERED) IRIS; S9 team names + `College: [TBD]` | Names yes; college differs from deck S9 `[TBD]` — update deck before submitting |
| 01 Agent name + sub-track | IRIS Payables Sentinel; Own idea: AP exception resolution; Web2 Agentic AI & Automation | S1 title + TRACK "Own idea: AP exception resolution" | Yes |
| 02 The job (one sentence) | Reconciles invoice vs PO/GR, drafts chase to right approver, pauses before releasing payment | S3 product idea; S4 workflow | Yes |
| 03 Trigger | Clerk chat "Sweep today's AP exceptions"; synthetic 8-invoice batch in mock inbox | S4 TRIGGER box (verbatim) | Yes |
| 04 Expected run length | 7 steps, 11+ tool calls, 3 sources; budget >=420s (~7 min) free cloud; recorded run 186.4s | S4 footer (420s) + S8 honest limits; `reports/latest.md` run-1: 186.4s, 11 tool calls, 25 events | Yes |
| 05 Model(s) and why | PRIMARY OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free` (free tier, Reconciler 8/8 twice incl. evidence); FALLBACK Ollama `qwen2.5:7b` ollama-local localhost:11434/v1 (privacy/offline) | S6 MODEL box + tech table; model-decision amendment (cloud primary, local fallback agent) | Yes |
| 06 Tools and Skills used | Custom MCP/HTTP (ERP/inbox/GR): named tools, `gated*:` release/send tools; Exa optional (trimmed: "no custom Skill" line dropped to fit box) | S6 TOOLS/SKILLS box ("Exa optional. Custom Skill: not claimed unless shipped") | Yes (trimmed) |
| 07 Design patterns (4+) | 1 Tool Approval (compulsory, Step 6 literal names) 2 Sub-Agents 3 MCP Tools & Skills 4 Context Engineering - each with where + why-fails-without; then "Not claimed: Memory (Zep), Sandbox (Daytona) - stretch only" | S7 capability table rows 01-04 + row 05/06 not-claimed line | Yes - exactly 4 claimed |
| 08 Irreversible actions gated | `erp.release_payment` Step 6 pre-payment (clean only); `inbox.send_email`/`inbox.send_chase` Step 6 Allow; reads/drafts ungated; DENY blocked release (invoice unchanged); ALLOW released (local fallback); cloud ALLOW pending quota | S7 bottom box; S4 step 6 gate; S8/lab notes (Allow+Deny verified); TASK-07 `tests/output-task07/live-evidence.md` (DENY on cloud, ALLOW on local) | Yes |
| 09 Sub-agents and roles | Root plan/gate/report; Reconciler 3-way match -> strict JSON w/ evidence; Chaser sequential after Reconciler, approver + draft_reply, never sends | S4 steps 3-4; S6 TrueForge box; S3 features | Yes |
| 10 Memory | No long-term memory provider claimed R1; Zep = stretch; state in TrueForge session/thread context only; prior outcomes NOT carried between runs | S7 "05 Memory ... not claimed (stretch)" (no Memory provider in agent spec) | Yes - truthfully not claimed |
| 11 Final report | Counts by classification; table invoice/PO/class/evidence/action/approval; drafts not sent; failures & recoveries; approval audit trail; <2 min | S3/S4 step 7; `reports/latest.md` section structure | Yes |
| 12 Top 3 failure modes | 1 ERP timeout - ERP-timeout injection verified live: retries, goods-receipt fallback, flagged in report (run 197.6s, 8/8); never release unverified. 2 Wrong approver/ambiguous: hold+escalate, never chase wrong person. 3 MCP/model failure: halt step only, root keeps plan, retry/report blocked, never silent/ungated | S8 failure-drill table (3 rows; row 1 now verified per TASK-07 `live-evidence.md` attempt 2) | Yes |
| 13 Data used | 100% synthetic committed fixtures: 8 invoices, 6 POs, 520-row ledger, emails, approver directory, chase threads, GR CSV, expected exceptions; no real data/keys; OpenRouter key env/server-side only; cloud sends synthetic only | S6 data row; S2 demo-example counts; S8 cost/stack line | Yes |
| 14 Framework and interface | `@truefoundry/trueforge` pinned exact 0.188.0 (never @latest); bundled TrueForge chat UI (plan, Allow/Deny, report); (trimmed: "no custom UI/TS SDK R1" dropped to fit the box) | S6 INTERFACE box + table (Frontend/Backend rows) | Yes (trimmed) |

## Cross-cutting checks

- [x] Model: cloud primary + local fallback everywhere (card 05 = deck S6 = decision amendment).
- [x] Tools: custom mock MCP T1-T3; Exa optional only (card 06 = deck S6).
- [x] Interface: TrueForge bundled chat UI (card 14 = deck S6).
- [x] Framework: pinned 0.188.0 present in extracted PDF text.
- [x] Data: "synthetic" present; no keys / no real data claimed.
- [x] Capabilities: exactly 4 claimed (Tool Approval compulsory + Sub-Agents + MCP + Context Engineering); Memory/Sandbox labeled not claimed (stretch).
- [x] 1 page only (`pdfinfo` Pages: 1), A4 portrait, ~313 KB (<=10 MB), built on the official template (same page size, branding, logos, boxes and footer).
- [x] All field numbers 01-14 + titles + "IRIS" present in extracted text; template hint texts absent from extracted text.
- [ ] User (guide) approval of the final card - pending (card awaits lead review; do not submit until approved).

## Placeholders / open items

- COLLEGE: filled on the card (`Late G. N. Sapkal College of Engineering, Nashik`, user-supplied 2026-12-12); deck S9 still says `[TBD]` — update the deck to match.
- Team emails/phones/years: not on the card (template header asks names only).
