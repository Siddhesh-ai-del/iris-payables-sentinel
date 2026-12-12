# Feasibility Report — Code Relay 5.0 Round 1 (Team IRIS)

```yaml
question: "Can Team IRIS ship a Prototype-tier Round-1 submission for the Agentic AI track by 2026-12-12, and what are the risks?"
decision-informed: "EOS Stage 1 → Stage 2 go/no-go"
verdict: "GO — high confidence on stack (TrueForge verified + smoke-tested locally); medium confidence on idea differentiation until Stage 2 picks the concept; 8-day budget sufficient for a scoped 4-capability demo"
confidence: "high (stack) / medium (idea)"
date: 2026-12-04
researcher: "session synthesis of technical-research-trueforge.md + competitor-research.md + problem-analysis.md"
```

## Verdict by feasibility class

| Class | Verdict | Evidence |
|---|---|---|
| **P0 — mandatory for any submission** (deck in official template, Agent Card, 5+ step agent design with Tool Approval, 4/6 capabilities) | **FEASIBLE** | All capability mechanics verified in official docs; deck/Agent Card are document work; no dependency on external accounts |
| **P1 — Prototype tier** (working sample demo agent + ≤3 min video with one live approval + final report + public GitHub repo) | **FEASIBLE** | TrueForge `npx` smoke-tested HTTP 200 on this machine; 4-capability core is keyless (Ollama + Exa MCP); mock data avoids real integrations |
| **P2 — stretch capabilities** (Sandboxed Code Execution via Daytona + built-in Skill; Memory via Zep) | **CONDITIONAL** | Both need free-tier signups (no credit card: Daytona $200 credit; Zep 10k credits/mo). Sandbox required for Skills/Code Mode. First-run bake latency unmeasured → pre-warm before demo |
| **P3 — skip / defer to Round 2** (hosted multi-user deployment, real ERP/email integrations, non-English UI polish, custom stdio MCP servers) | **NOT NOW** | Local-mode only for Round 1 (docs: non-production, fine for demo); remote-URL MCP only; time-boxed |

## Time budget (8 days to 2026-12-12 23:59 IST)

| Day | Focus | Exit criterion |
|---|---|---|
| D1 (Dec 4–5) | Stage 2 plan + idea pick; `ollama pull` model + validate tool-calling; TrueForge pinned v0.188.0 agent scaffold | Agent runs a 5-step job on local model |
| D2–D3 | Core loop: Tool Approval gates, sub-agent split, mock tools (≥2 data sources), failure recovery path | End-to-end run with ≥1 failure recovered + 1 approval pause |
| D4–D5 | Final report generator (<2 min readable), context-engineering demo (large tool output), Memory (Zep) if stable | Rubric-mapped capability walkthrough passes |
| D6–D7 | Demo video (≤3 min: one live approval + final report), deck fill (official PPTX), Agent Card, public repo + README | All Prototype-tier artifacts exist |
| D8 (Dec 12) | Full dry-run from clean state, proofread, export PDF, upload before 23:59 IST | Submission complete, buffer ≥4 h |

⚠️ H2 rule: if any phase overruns >25%, cut P2/P3 (Daytona/Zep/Memory) before touching P0/P1 — deck + 4-keyless-capability demo is the guaranteed floor.

## Technical risks (ranked)

1. **Ollama tool-calling fidelity untested** (HIGH impact, MEDIUM likelihood) — local model may fail tool-call formatting, breaking the whole demo loop. Mitigation: D1 validation; fallback = free-tier cloud model (Gemini free tier) via TrueForge `custom`/catalog provider; Ollama models with strong tool support (e.g. qwen2.5-coder/llama3.1-class) pulled in advance.
2. **Fast-moving upstream, breaking change 0.185.0** (MEDIUM, HIGH likelihood if unmanaged) — pin `@truefoundry/trueforge@0.188.0` exactly; use only current official docs; ignore third-party tutorials.
3. **`@write`/`@destructive` approval groups miss unlabeled tools** (HIGH if it happens, LOW likelihood) — gate irreversible tools by literal name or `@all`; verify gate fires in demo rehearsal (this is the compulsory capability — a miss is fatal).
4. **Daytona/Zep signup friction or bake latency** (MEDIUM, MEDIUM) — these are P2; sign up early or drop without touching P0/P1.
5. **Demo video quality** (MEDIUM, HIGH) — script it: one live approval + final report exactly as rubric demands; ffmpeg available for recording/editing.
6. **SDK package-name conflict** (`@truefoundry/trueforge-sdk` vs `trueforge-core` per brief vs docs) (LOW) — verify at build time; deck declares interface as "TrueForge chat UI + HTTP API" unless SDK is actually used (chat UI path is safest).

## Unknowns (explicit; not merged into findings)

- End-to-end Ollama tool-calling under TrueForge — untested until D1.
- Whether registered teams see additional/narrowed problem statements on Unstop (research used the downloaded PDFs).
- Round-2 judging criteria (only "live pitch: idea, product, business strategy" known) — `[UNVERIFIED]`, do not optimize beyond stated Round-1 rubric.
- CSM PPI selection mechanics — one README sentence only.
- Memory provider constraint: Zep is the only shipped provider; free-plan adequacy untested.

## Idea differentiation summary (input to Stage 2)

Competitor research verdict: all four brief-starter categories (support/helpdesk/analyst/incident) are commercially **and** OSS-saturated. Ranked Web2 pick: **AP exception-chasing agent** (invoice↔PO↔GR mismatch across email/ERP/spreadsheet → chases approver → pauses before payment release → 2-min report) — the brief's overview names "chasing approvals" but no starter card owns it, and money-release makes Tool Approval + failure drill load-bearing for the 50 rubric points hanging on design+safety. Alternatives: post-filing grievance exception agent (Bharat backup), delegation-credential agent (Web3 — out of scope now that Track 1 is chosen).

## Success definition (Stage 1 exit)

- [x] All 5 recon artifacts exist with sourced claims
- [x] Environment/toolchain verified (Node 26 ✓, TrueForge smoke-test ✓, Ollama present, model pull pending)
- [ ] User approves Stage-1 summary → Stage 2 (idea + architecture plan)
