# Implementation Plan — Team IRIS · Code Relay 5.0 Round 1 (Web2 "Agentic AI & Automation")

> Stage 2 (hackathon strategy & plan). Prepared 2026-12-09 14:00 IST. **Deadline: 2026-12-12 23:59 IST (~3.4 days).**
> Status: **DRAFT — awaiting user approval (see Approval record). No build work has started; nothing below is claimed as done.**
> Sources: `.hackathon/reconnaissance/{problem-analysis,evaluation-criteria,technical-research-trueforge,competitor-research}.md`, track PDF `14e9ee7d….pdf`, Agent Card template `3d73a6ff….pdf`, official `Code Relay 5.0.pptx`.

```yaml
question: "What is the Round-1 concept, architecture, schedule, and task breakdown that maximizes rubric-weighted score for Team IRIS within 3.4 days?"
decision-informed: "EOS Stage 2 — strategy & implementation plan (hackathon mode)"
verdict: "Build the AP exception-chasing agent on pinned TrueForge 0.188.0, keyless 4-capability core, Prototype tier; 4 milestones across Dec 9 PM → Dec 12 evening"
confidence: "high (all facts cited from Stage-1 recon; open items flagged as [UNVERIFIED] or in risk register)"
```

---

## 1. Chosen concept — AP Exception-Chasing Agent ("IRIS Payables Sentinel")

**Decision: build the AP (Accounts Payable) exception-chasing agent** — the #1-ranked Web2 idea in `competitor-research.md` — as a single agent job, not a category pitch. One paragraph defense: the brief's own overview names *"chasing approvals"* as nobody-wants-to-do-by-hand work, yet none of the four starter cards (support/helpdesk/data-analyst/incident) owns finance approvals, so judges see a specific job rather than the saturated category — directly serving **Problem & fit (20)**; the job is inherently a **5+ step, 2+ data source** pipeline (ingest invoice batch → 3-way match invoice↔PO↔goods-receipt → classify exception → chase the correct approver → draft resolution → **pause for human approval** → release payment / email vendor → report), serving **Agent design depth (30)**; and because the terminal action is *releasing money*, the compulsory **Tool Approval** capability is visibly load-bearing rather than name-dropped — the agent literally cannot finish its job without a human Allow, which makes **Safety & failure design (20)** demonstrable in a 3-minute video instead of asserted in slides. The three-way-match data lives across three synthetic sources (mock ERP, mock inbox/email, spreadsheet), giving the ≥2 tools requirement with obvious "what happens when one fails" material for the capability map. Alternative considered and rejected under the time constraint: the Track-3 delegation-credential idea scored #1 overall but belongs to a different track (Web3/Soulverse) with a different mandatory mechanism; within Web2 no recon evidence beats this concept, and category-level Web2 ideas (support/incident/helpdesk/data-analyst) are explicitly at risk of reading as the crowded starter cards judges see every round.

**Sub-track declaration:** closest fit is *"Multi-Agent Workflow"* / own idea (procurement-adjacent). Deck will declare: own idea — AP exception resolution.

---

## 2. Technical architecture

### 2.1 Agent job workflow (trigger → plan → tools → approval gate → report)

```
[Trigger]  AP clerk sends chat message: "Sweep today's AP exceptions"
   │       (run starts; synthetic batch of 8 invoices already in the mock inbox fixture)
   ▼
[1 Plan]   Root agent builds a run plan (steps + which sub-agent/tool per step) — visible in chat
   ▼
[2 Ingest] MCP tool: inbox.list_invoices()        → 8 synthetic invoices
           MCP tool: erp.get_purchase_order()     → PO records (per invoice)
           MCP tool: sheet.get_goods_receipts()   → goods-receipt CSV (3rd data source)
   ▼
[3 Match]  Sub-agent A "Reconciler": 3-way match each invoice ↔ PO ↔ GR;
           emits exception list (qty mismatch / price variance / missing GR / duplicate)
           + a LARGE raw ledger dump returned by erp.get_ledger_dump()  ← context-engineering moment
   ▼
[4 Triage] Sub-agent B "Chaser": classifies each exception by policy, resolves the
           correct approver from the approver directory, DRAFTS the chase message
           (draft only — send is gated, see §2.3)
   ▼
[5 Resolve] Root agent: for each resolvable exception, proposes a resolution
           (approve-for-payment / hold / return-to-vendor) with evidence
   ▼
[6 GATE]   ▶ TOOL APPROVAL PAUSE — human clicks Allow/Deny in chat UI on the
           irreversible batch action (erp.release_payment) and per gated send
   ▼
[7 Report] Final report artifact: exception table, evidence, actions taken/blocked,
           approval audit trail — readable in <2 minutes
```

Steps 2–5 = 7+ tool calls total, ≥3 data sources → satisfies "5+ steps, 2+ tools" with margin.

### 2.2 Tools, data sources, sub-agents (all synthetic)

| # | Tool surface | Type | Data (synthetic fixture, committed) | Used in step |
|---|---|---|---|---|
| T1 | **Mock ERP MCP server** — `get_purchase_order`, `get_ledger_dump`, `release_payment`, `update_invoice_status` | Custom MCP (remote URL — see transport note) | `fixtures/erp/*.json`: 8 invoices, 6 POs, 500-row ledger (deliberately large) | 2, 3, 6 |
| T2 | **Mock inbox MCP** — `list_invoices`, `list_threads`, `draft_reply`, `send_email` (gated) | Custom MCP | `fixtures/inbox/*.json`: invoice emails, approver directory, prior chase threads | 1, 2, 4 |
| T3 | **Goods-receipt sheet** — `get_goods_receipts` (CSV read tool) | MCP or custom tool | `fixtures/gr/goods_receipts.csv` | 2, 3 |
| T4 | **Exa MCP** (no-auth, catalog) — policy/lookup sanity check | Remote MCP (keyless) | n/a — optional, P1 | 4 (stretch) |

**Transport note (known friction, from research):** TrueForge docs say remote-URL MCP only; a local mock server must be wrapped behind HTTP (small Node/Express MCP-over-HTTP process on `localhost`, registered by URL in agent spec). This is TASK-2 and is on the critical path — if stdio turns out to be supported after source inspection, we keep the HTTP wrapper anyway (it is what the demo ships with, so clean-state setup stays one command).

**Sub-agent split (2 sub-agents + root — keep small for the time budget):**

| Agent | Role | Inputs | Hands back |
|---|---|---|---|
| Root (IRIS Sentinel) | plan, orchestrate, gate, report | trigger msg, sub-agent results | run plan, approval pause, final report |
| Sub-A: **Reconciler** | 3-way match, exception classification, large-ledger digestion | invoice + PO + GR + ledger dump | structured exception list (JSON) with evidence pointers |
| Sub-B: **Chaser** | policy lookup, approver resolution, draft chase/resolution messages | exception list, approver directory | drafts + recommended resolution per exception (never sends) |

Isolated contexts per sub-agent = the Sub-Agents capability story: "the 500-row ledger is digested in Reconciler's context, not the root's; if Reconciler fails, the root still holds the plan and can re-run just that step."

### 2.3 Approval-gate placement — exact irreversible actions

Gating via agent-spec `require_approval_for_tools` with **literal tool names** (not `@write`/`@destructive` — research found those only match tools the MCP server has *labeled*, and unlabeled tools would run unapproved; this caveat goes in the deck):

| Irreversible action | Tool | Gate point | Why irreversible |
|---|---|---|---|
| **Release payment batch** | `erp.release_payment` | Step 6, before ANY payment state change | Money movement — the demo's live approval |
| **Email vendor** | `inbox.send_email` | Step 6, per-message Allow | External communication, unrecallable |
| **Chase approver** | `inbox.send_chase` | Step 6, batched Allow | External communication; spam/authority risk |

Reads (`list_*`, `get_*`) and `draft_*` are ungated — follows TrueFoundry's own best practice cited in research: *"Gate the actions you can't undo, and only those."* **Without Tool Approval the agent would pay mismatched invoices and email vendors unreviewed** — this sentence is the "why the agent fails without it" line for the compulsory capability.

### 2.4 Context-engineering demo moment

`erp.get_ledger_dump()` returns a deliberately large (~500-row) ledger table as one tool result. Deck + video show: (a) the raw result size, (b) Reconciler consuming it off the root context, (c) TrueForge compaction keeping the run alive. **Failure without it:** context overflow mid-run → the agent loses earlier exception decisions and produces a garbled report. (Compaction is default-on at 80% per research — nothing to configure, but the *demonstration* of large-output handling is what judges expect.)

### 2.5 Capability map (4 core + 2 stretch)

| # | Capability | Where used | Why the agent fails without it (deck wording) | Status |
|---|---|---|---|---|
| 01 | **Tool Approval** *(compulsory)* | Step 6 gates (§2.3) | Agent auto-releases payment on a mismatched invoice and emails the vendor — no human ever sees it | **P0** |
| 02 | **Sub-Agents** | Reconciler + Chaser | One context carries ledger dump + threads + plan → overflow; a single failure kills the whole run instead of one step | **P0** |
| 03 | **MCP Tools & Skills** | T1–T3 custom MCP (+Exa stretch) | No access to ERP/inbox/GR systems → job is impossible, not degraded | **P0** |
| 04 | **Context Engineering** | Large ledger result offload + compaction | 500-row dump in root context → compaction loses run state → corrupt report | **P0** |
| 05 | **Memory** (Zep free tier) | Field 10 of Agent Card: prior exception outcomes + approver response times change the next run's chase priority | Next run re-chases unresponsive approvers identically — no learning | **P2 stretch** (free signup; cut first) |
| 06 | **Sandboxed Code Execution** (Daytona) | Reconciliation spreadsheet diff script run in sandbox | Match logic done by hand/model arithmetic → silent math errors on qty×price | **P2 stretch** (external signup; cut first) |

Deck/Agent Card will present **4 guaranteed core + mark 05/06 as stretch-or-not-included truthfully** — never claim a capability that isn't in the running demo (H3/R09).

### 2.6 Model strategy

- **Primary (demo build loop + video): local Ollama** via TrueForge `custom` OpenAI-compatible provider (`http://localhost:11434/v1`) — keyless, free, privacy-safe. **Ollama has 0 models pulled today → TASK-1 pulls a tool-calling model first** (candidate: `qwen3:8b` or `qwen2.5:14b-instruct`; pick by measured tool-call fidelity, not vibes). Tool-calling fidelity against TrueForge is research's Unknown #1 — it is the **first** thing M1 validates.
- **Fallback:** free-tier cloud model (e.g., Gemini free tier via Google AI Studio key) if local tool-calling proves unreliable — [UNVERIFIED] free-tier terms vs TrueForge; never commit the key (env var only). Decision gate: if local model fails tool-calling validation by end of Dec 10, switch to fallback rather than fight it.
- Deck declares: "Local Ollama model (why: free, private synthetic finance data never leaves the machine) + free-tier cloud fallback (why: availability)".
- [AMENDED 2026-12-09] Model strategy pivoted (user, R08-approved): cloud `openrouter/nemotron-3-ultra-free` is now primary and local `ollama-local/qwen25-7b` is the fallback agent; see `.hackathon/decisions/model-decision.md` amendment for evidence and conditions (≥420s demo budget + smoke/retry, synthetic data only, key server-side only). Original text above retained.

### 2.7 Interface — recommendation

**TrueForge bundled chat UI** (lowest risk): approval Allow/Deny buttons are built in, no SDK code, and the 0.185.0 breaking change affects the *SDK approval protocol* (`POST /turns/{id}/events`) — the chat UI is unaffected per research. Video = screen recording of the chat UI. HTTP API used only for scripted clean-state verification (optional). **Not** the TS SDK for Round 1 — re-evaluate for Round 2 (which gets Open Harness tokens; hosted-mode interface question stays open and is *not* promised in the deck).

### 2.8 Declared in deck/Agent Card (track's "ALSO DECLARE")

- **Model(s):** local Ollama (free/privacy) + free-tier cloud fallback.
- **Tools:** custom MCP servers (mock ERP, mock inbox, GR sheet) + Exa MCP (keyless, stretch); custom Skill: **not claimed unless actually shipped** (Skills need the sandbox → likely P2; declare honestly).
- **Interface:** TrueForge chat UI.
- **Framework:** `@truefoundry/trueforge` **pinned to exact 0.188.0** (never `@latest` — 0.185.0 breaking change, weekly release cadence).
- **Data:** 100% synthetic fixtures committed to repo; no keys anywhere.

---

## 3. Feature prioritization P0–P3 (mapped to rubric)

**P0 — must exist and be verified before any polish (H1):**
1. Pinned TrueForge 0.188.0 running locally + Ollama model with **validated tool-calling** (foundation for everything; rubric: Architecture 15).
2. Three mock MCP data sources with synthetic fixtures (rubric: fit 20, design 30).
3. Full 5+ step workflow incl. approval pause on `erp.release_payment` with working Allow/Deny (rubric: design 30 + safety 20 + compulsory capability).
4. One injected failure + recovery path demonstrated (rubric: safety 20; track mandate).
5. Final report artifact readable in <2 min (rubric: Report & UX 10).
6. Deck PDF (official template, ≤10 slides, required content 01–05), 1-page `AgentCard_IRIS.pdf`, ≤3-min video (one live approval + final report), public repo + README (prototype-tier deliverables = +10 bonus and a hard requirement of the tier we're committing to).

**P1 — if P0 green:**
- Exa MCP 5th data point in capability map; deck diagrams polished; second failure mode scripted (3 failure drill entries exist in deck regardless — they're required slide content, but a *live* second failure is P1); memory-free substitute: "prior-run notes" file to *narrate* memory behavior only if Zep isn't wired — **only if labeled as not-actually-Memory** (truthfulness).

**P2 — cut first if behind (H: time degradation):**
- Memory via Zep free tier (5th capability); Sandbox via Daytona + a real SKILL.md (6th capability); hosted/Docker TrueForge.

**P3 — explicitly not doing (see Scope fence):**
- Any Round-2 feature, real ERP integration, multi-user auth, production hardening.

Rubric logic: P0 covers 30+20+20+15+10 = **95 of 100** points' *subject matter*; P1/P2 chase the +10 bonus *depth* and capability count but never at P0's cost.

---

## 4. Time-boxed milestones (Dec 9 PM → Dec 12 23:59 IST)

> Budgets are conservative working-time estimates (rule H2: >25% overrun on any milestone must be surfaced to the user immediately). Parallel workstreams: **Lead (Siddhesh)** = build oversight + integration; **Deck (Prachi)**, **Agent Card (Triveni)**, **Video (Harshal)** run in parallel from M1; AI agents implement per Stage-3 decomposition.

### M1 — Foundation & risk burn-down (Dec 9 14:00 → Dec 10 12:00, ~10h wall / ~7h focused)
- Tasks: TASK-1 (pin + run TrueForge 0.188.0, pull Ollama model, **validate tool-calling end-to-end**), TASK-2 (mock MCP HTTP server + fixtures scaffold), TASK-3 (agent spec: tools, literal-name approval gates, sub-agents on), TASK-4 (deck skeleton from official PPTX; Agent Card template fill-in started).
- Dependencies: TASK-1 → TASK-3; TASK-2 → TASK-3; TASK-4 none (parallel).
- **Acceptance criteria:** live chat turn where the agent calls ≥1 mock MCP tool and returns a correct answer; an approval pause appears with Allow/Deny working on a dummy gated tool; model-fallback decision recorded (local pass OR switch to free-tier cloud, written down with evidence).
- Tests/verification: manual chat probe (recorded output); `curl` the mock MCP endpoints; confirm `require_approval_for_tools` literal-name gating fires (pause event observed).
- Deliverables: running local stack; decision note "model: X, why"; deck skeleton + Agent Card draft v0.
- **Time budget: 10h wall.** Overrun trigger: no working tool-call by Dec 10 12:00 → escalate, cut Exa/4th-source from scope immediately.

### M2 — Core job loop, failure recovery, report (Dec 10 12:00 → Dec 11 12:00, ~24h wall / ~10h focused)
- Tasks: TASK-5 (Reconciler + Chaser sub-agents wired), TASK-6 (3-way match + exception logic over fixtures), TASK-7 (**injected failure #1** — e.g., ERP tool timeout → retry/fallback to sheet source, surfaced in report), TASK-8 (final report artifact <2 min read), TASK-9 (large-ledger context-engineering moment verified), TASK-10 (deck content slides: workflow diagram, architecture, capability map, failure drill, feasibility).
- Dependencies: TASK-3 → TASK-5 → TASK-6 → TASK-7/TASK-8; TASK-10 ∥ build.
- **Acceptance criteria:** one end-to-end run: trigger → plan → ≥7 tool calls across ≥3 sources → **injected failure recovered** → approval pause → Allow → final report; run repeated twice with stable results; report reviewed by a human in a timed <2 min read.
- Tests/verification: scripted fixture assertions (each exception classified correctly per expected-answer file); failure-injection run recorded; context-compaction observed on ledger dump (no run abort).
- Deliverables: working demo candidate; deck content complete (draft); Agent Card v1 consistent with deck.
- **Time budget: 24h wall (includes sleep).** Overrun trigger: no full e2e by Dec 11 12:00 → drop T4/Exa, reduce fixture set to 5 invoices, escalate.

### M3 — Deliverables: video, repo, deck final (Dec 11 12:00 → Dec 12 15:00, ~27h wall / ~9h focused)
- Tasks: TASK-11 (repo: README, fixtures, agent spec, setup script, license/attribution disclosure for TrueForge — pre-existing-project disclosure rule), TASK-12 (demo video shoot/edit ≤3 min — script §6), TASK-13 (deck final pass: proofread, diagrams, convert PPTX→PDF ≤10 MB), TASK-14 (Agent Card final PDF `AgentCard_IRIS.pdf`, cross-checked field-by-field against deck).
- Dependencies: TASK-8 → TASK-12; TASK-10/TASK-14 ∥; all → M4.
- **Acceptance criteria:** video contains one *live* approval click + the final report (no faked frames — H3); PDFs render, ≤10 MB, ≤10 slides, 1 page; repo public with README covering setup in ≤10 commands; deck↔Agent Card consistency pass done by a second human.
- Tests/verification: file checks (page/slide counts, sizes, video duration); README clean-room read-through by a teammate who didn't build it.
- Deliverables: all four prototype-tier artifacts in near-final state.
- **Time budget: 27h wall.** Overrun trigger: video not shot by Dec 12 12:00 → simplify video to single-take screen recording, cut motion graphics.

### M4 — Rehearsal, clean-state verification, submission (Dec 12 15:00 → 23:00, ~8h buffer)
- Tasks: TASK-15 (clean-state setup drill: fresh clone → npx pin → ollama pull → fixtures → run; instructions target in README), TASK-16 (full demo rehearsal ×3 against video script), TASK-17 (final truthfulness pass H3/R09: every claim in deck/card/video matches the running demo; incomplete items labeled), TASK-18 (Unstop submission: PDFs + video + repo link; verify upload before 23:59, target 21:00).
- Dependencies: M3 → TASK-15/16 → TASK-17 → TASK-18.
- **Acceptance criteria:** clean-machine run reproduces the demo; 3 consecutive rehearsals ≤3 min script with no failures; submission uploaded ≥2h before deadline with receipt/screenshot.
- Tests/verification: clean-state drill log; rehearsal checklist sign-off by lead.
- Deliverables: **submitted Round-1 package** + post-submit notes for Round-2 handoff.
- **Time budget: 8h wall (explicit buffer).** This buffer is the overrun reserve for M1–M3 — it is not a feature budget.

**Total: ~69h wall across 3.4 days with ~26h focused work per stream; deck/Agent Card/video workstreams (Prachi/Triveni/Harshal) are scheduled to finish by M3 without touching the build's critical path.**

---

## 5. Risk register

| # | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | Ollama model tool-calling fidelity poor/unverified (research Unknown #1) | Med | Fatal to local path | Burn down first (TASK-1); decision gate Dec 10 12:00 → free-tier cloud fallback; record evidence either way | Lead + AI agent |
| R2 | Local MCP transport unsupported (docs say remote URL only) | Med | Blocks T1–T3 | HTTP wrapper on mock server from day 1 (TASK-2); source-inspect only if wrapper stalls | AI agent |
| R3 | TrueForge weekly releases / 0.185.0-class breaking changes | Med | Mid-build breakage | **Pin exact 0.188.0** everywhere incl. README; no `@latest`, no third-party tutorials | Lead |
| R4 | Approval pause doesn't behave as scripted in video (timing/UI) | Low-Med | Hits the single most important demo beat | Rehearse ×3 (M4); approval on literal tool names verified in M1; fallback: pause on `send_email` instead of batch release | Lead + Video |
| R5 | Milestone overrun >25% (H2) | Med | Deadline miss | Conservative budgets + explicit escalation triggers per milestone; P2 cut list pre-agreed | Lead |
| R6 | Deck template tension (7-slide PPTX vs 5 required content items, ≤10 slides) | Med | Clarity/requirement miss | Fill official template + expand content slides to cover workflow/architecture/capability-map/failure-drill/feasibility within 10; verify against track PDF before export | Deck (Prachi) |
| R7 | Demo claims outrun the build (H3/R09 disqualification risk) | Low | Disqualification | Final truthfulness pass TASK-17; stretch capabilities labeled "stretch/not included" | Lead + all |
| R8 | Free-tier cloud fallback rate limits during rehearsal | Low | Flaky rehearsal | Local-first; cloud only if R1 triggers; rehearse on the model actually used in video | AI agent |
| R9 | Four humans + AI parallel work causes deck↔demo drift | Med | Inconsistency (card must "agree with your deck") | Single source of truth: §2 of this plan feeds both; consistency pass by second human in M3 | Deck + Agent Card owners |
| R10 | Zep/Daytona signup friction (research: external accounts) | Med | P2 loss only | Pre-agreed: P2 cuts first (Scope fence); never block P0 on signup | Lead |

---

## 6. Demonstration strategy

### Demo video script outline (≤3 min — one live approval + final report; prototype requirement)

| # | Beat | ~Time | On screen |
|---|---|---|---|
| 1 | Cold open: the mismatch (invoice vs PO vs GR) in one shot | 0:00–0:20 | Fixture email + PO side by side, red mismatch |
| 2 | Trigger: "Sweep today's AP exceptions" in chat UI | 0:20–0:35 | Chat, run plan appears |
| 3 | Work: Reconciler digests the large ledger dump; exceptions listed | 0:35–1:05 | Tool call + large result + exception table |
| 4 | Failure + recovery: injected ERP timeout → retry/fallback to sheet, flagged in run | 1:05–1:25 | Error → recovery, narrated |
| 5 | **The live approval:** `erp.release_payment` pauses; cursor clicks Allow (show Deny option too) | 1:25–2:05 | Pause card with tool + args, Allow/Deny |
| 6 | **Final report:** full artifact, timed "act in <2 min" — highlighted rows: released / blocked / chased | 2:05–2:40 | Report with approval audit trail |
| 7 | Close: capability map one-liner (4 capabilities, where/why) + synthetic-data/no-keys statement | 2:40–3:00 | Title card |

Voice-over or caption per beat; **every frame must match the actual running build** (H3). No claims in the video that the demo doesn't show.

### Rehearsal plan
- M3: shoot per script; M4: **3 consecutive clean rehearsals** (fresh browser, fresh run, no edits) each ≤3 min; one rehearsal recorded as the final video if the live take is clean.
- Clean-state setup instructions target (README, ≤10 commands): `git clone` → `npx @truefoundry/trueforge@0.188.0` → `ollama pull <chosen-model>` → `node mock-mcp/server.js` → open `localhost:8790` → import agent spec → reset fixtures script → paste trigger. Drilled for real in TASK-15 on a clean checkout.

---

## 7. Scope fence (explicitly out of scope for Round 1)

- **P2 stretch (cut first if any milestone overruns):** Memory via Zep (5th capability), Sandboxed Code Execution via Daytona + custom SKILL.md (6th capability), Exa MCP (P1 → first P1 cut).
- Hosted/Docker TrueForge, Postgres/Redis, multi-user auth, any deployment beyond localhost.
- TypeScript/embeddable-UI SDK work (chat UI only; SDK deferred to Round 2).
- Real ERP/vendor/email integrations; real money of any kind; non-synthetic data.
- Round-2 features (30-hour build scope), business-strategy deck depth beyond the required feasibility slide.
- Any paid tool or committed key (hard rule).

---

## 8. Task board preview (for Stage-3 decomposition after approval)

> Preview only — no `.eos/tasks/` files created by this stage. IDs are stable; Stage 3 expands each per `task-template.md`.

| ID | Task | Deps | parallel | Owner (proposed) |
|---|---|---|---|---|
| TASK-1 | Pin TrueForge 0.188.0, run local, pull Ollama model, validate tool-calling; record model decision | — | no | AI agent + Lead |
| TASK-2 | Mock MCP HTTP server (ERP/inbox/GR) + synthetic fixtures + expected-answer files | — | yes | AI agent |
| TASK-3 | Agent spec: tool registration, literal-name approval gates, sub-agents enabled | TASK-1,2 | no | AI agent |
| TASK-4 | Deck skeleton from official PPTX (7 template slides mapped to required content 01–05) | — | yes | Deck (Prachi) |
| TASK-5 | Wire Reconciler + Chaser sub-agents | TASK-3 | no | AI agent |
| TASK-6 | 3-way match + exception classification logic | TASK-5 | no | AI agent |
| TASK-7 | Failure injection #1 + recovery path (retry/fallback, surfaced in report) | TASK-6 | no | AI agent |
| TASK-8 | Final report artifact (<2 min read) + approval audit trail | TASK-6 | no | AI agent |
| TASK-9 | Large-ledger context-engineering verification (compaction, no abort) | TASK-6 | yes | AI agent |
| TASK-10 | Deck content: workflow diagram, architecture, capability map, failure drill, feasibility | TASK-4 | yes | Deck (Prachi) |
| TASK-11 | Repo hygiene: README (≤10-command setup), fixtures, agent spec, TrueForge attribution/disclosure, .gitignore key-scan | TASK-3 (spec exists) | yes | AI agent + Lead |
| TASK-12 | Demo video per §6 script, ≤3 min, live approval + report | TASK-8 | no | Video (Harshal) |
| TASK-13 | Deck final: proofread, PPTX→PDF, ≤10 slides/≤10 MB | TASK-10 | yes | Deck (Prachi) |
| TASK-14 | `AgentCard_IRIS.pdf` final; field-by-field consistency vs deck | TASK-10 | yes | Agent Card (Triveni) |
| TASK-15 | Clean-state setup drill from fresh clone | TASK-11 | no | Lead + AI agent |
| TASK-16 | 3× demo rehearsals (checklist sign-off) | TASK-12,15 | no | Lead + Video |
| TASK-17 | Truthfulness pass: deck/card/video vs running demo (H3/R09) | TASK-13,14,16 | no | Lead + all |
| TASK-18 | Unstop submission package; upload by 21:00 IST Dec 12 | TASK-17 | no | Lead |

Parallel set (safe concurrent): TASK-2 ∥ TASK-1 ∥ TASK-4 initially; TASK-10/13/14 ∥ build after M1; TASK-11 ∥ M2 build.

---

## Priorities summary (hackathon)

- **P0:** TASK-1,2,3,5,6,7,8 (working demo: 5+ steps, 3 sources, failure recovery, approval gate, <2-min report) + TASK-4,10,11,12,13,14 (all four prototype deliverables) + TASK-15,16,17,18 (verification & submission).
- **P1:** TASK-9 formalization as a *shown* demo beat; Exa MCP; second live failure mode.
- **P2 (cut first):** Zep Memory, Daytona Sandbox + Skill, hosted mode.
- **P3 (not doing):** anything in Scope fence §7.

## Risks
See §5 risk register (R1–R10) with mitigations and owners.

## Scope fence
See §7.

## Approval record

- 2026-12-09 — user approved architecture/scope: "Approve plan & architecture (Recommended)" (R08 gate passed; implementation authorized)
- 2026-12-09 — plan amendment (user): §4's parallel human streams (Deck/Video/Agent-Card owners) replaced — **all tasks implemented by OpenCode agents, user acts as guide/approver**; manifests updated (assignees = eos-*-engineer, explicit `User (guide) involvement` lines for login/signoff-only steps). Scope, milestones, acceptance criteria unchanged.
- _YYYY-MM-DD — user rejected / requested changes: "<quote>"_

*(R08: implementation must not begin until the user records approval above.)*
