# Problem Analysis — Code Relay 5.0 (Round 1)

```yaml
question: "What must Round-1 submission deliver to be shortlisted, and what is the repo/environment state?"
decision-informed: "EOS Stage 1 — grounds Stage 2 strategy"
verdict: "Submission = 1 idea, official PPT template + track-specific required content; prototype tier adds demo video + GitHub repo; deadline 2026-12-12"
confidence: "high (all competition facts from user-provided PDFs/PPTX/README)"
date: 2026-12-04
researcher: "session (repo inspection) + eos-researcher (external)"
```

## Repository / workspace state

- Path: `/home/siddhesh/Projects/Code Relay 5.0` (git initialized 2026-12-04 during EOS setup; no prior code).
- Contents: `README.md`, official PPT template `Code Relay 5.0.pptx` (7 slides), 6 competition PDFs.
- **No existing implementation.** Everything must be built from scratch. Pre-existing-project disclosure rule therefore trivially satisfied for now; if we adopt open-source code (e.g. TrueForge), disclose it as required.

### Materials inventory (extracted via pdftotext to /tmp/opencode/cr5/)

| File | Content |
|---|---|
| `14e9ee7d….pdf` | Web2 **Agentic AI & Automation** problem statement (TrueFoundry TrueForge) — 3 pp |
| `b7a0a622….pdf` | Web2 **AI for Bharat** problem statement — 3 pp |
| `52337d21….pdf` | Web3 **AI × Web3** (Soulverse) problem statement — 2 pp |
| `5cfa1f7f….pdf` | Web3 **Onchain Payments** problem statement — 2 pp |
| `3d73a6ff….pdf` | **Agent Card template** (Agentic AI track) — 14 fields, 1 page |
| `43413a51….pdf` | **Agent Card template** (AI for Bharat track) — 13 fields, 1 page |
| `Code Relay 5.0.pptx` | Official pitch template — 7 slides (see below) |
| `README.md` | Event overview, timeline, rules (teams 2–4, locked after registration, one submission) |

**Missing:** Social track (Web2) problem statement — flag to user.

### Official PPT template structure (must be reused)

1. YOUR IDEA (title, team, domain, track)
2. 01 PROBLEM STATEMENT
3. 02 PRODUCT IDEA
4. 03 HOW UNIQUE IS IT?
5. 04 TECH STACK
6. TEAM MEMBERS (lead + up to 3)
7. REACH OUT (remove before submission)

⚠️ Tension to resolve in Stage 2: Web2 PDFs specify required slide *content* (workflow diagram, architecture, capability map, failure drill, feasibility) and say "max 10 slides, official template"; the provided PPTX has 5 generic content slides. Resolution likely: fill the official template AND ensure required content is covered (template permits expanding content slides; ≤10 slides cap). Confirm against Unstop page if possible.

## Competition requirements (verbatim-grounded)

### Track A — Web2 Agentic AI (TrueFoundry)
- Agent completes a real job: **5+ steps, 2+ tools/data sources**; must plan, act, **recover from ≥1 failure**, **pause for human approval before irreversible actions**, end with a **report actionable in <2 min**.
- Built around **TrueForge** (MIT, open-source agent harness).
- **Mandatory: ≥4 of 6 TrueForge capabilities; Tool Approval is compulsory** — with stated failure impact for each. (Capabilities: Tool Approval, Sub-Agents, Memory, Context Engineering, MCP Tools & Skills, Sandboxed Code Execution.)
- Declare: models (provider + why), tools (MCP + custom Skills), interface (chat UI / TS SDK / embeddable UI / HTTP API).
- Ground rules: free tiers / open-source models only; synthetic/anonymized data; never commit API keys. Shortlisted teams get Open Harness tokens for Round 2.
- REJECTED: generic Q&A, chat-with-PDF, plain RAG, resume screeners, study buddies.
- Sub-track ideas (pick one or bring own): Support Resolution, Internal Helpdesk, Data Analyst, Incident Response, Multi-Agent Workflow.

### Track B — Web2 AI for Bharat
- Solve one real problem for the "last user in the line" (basic phone, weak network, other language, assisted mode). Any stack; TrueForge optional.
- Sub-tracks: Governance & Public Services / Healthcare-Education-Rural Livelihoods / FinTech & Financial Inclusion / Mobility-Trade-Infrastructure.
- **Mandatory: ≥4 of 6 pillars; Privacy & Consent compulsory.** (Pillars: Privacy&Consent, Inclusive Access, Low-bandwidth & Offline, Interoperability, Auditability & Human Oversight, Scale & Operations.) Name-drop = zero.
- Declare: problem/users, models+stack+why, data source (synthetic/anonymized/open), interface.
- REJECTED: generic chatbots, chat-with-PDF, plain RAG, form-online-only apps.

### Track C — Web3 AI × Web3 (Soulverse)
- Real problem using AI + decentralized identity/verifiable credentials; essential (not bolted-on) tech use; simple for Web3 newcomers; human confirmation on anything moving funds; feasible in 30 h. Testnet/synthetic only, no real money/keys.
- Sub-tracks: Identity for AI Agents / Autonomous Agent Payments / Verifiable Education & Skills / Trusted Commerce / Identity-Powered Financial Services.
- Declare: chain + why, smart contracts + tools, first user, identity frameworks/standards.
- REJECTED: AI wrappers posting output to chain, token launches, trading bots.

### Track D — Web3 Onchain Payments
- Real payment problem where blockchain is central; simple for first-timer; safe fee/network/mistake handling; buildable in 30 h. Testnet/free RPC only.
- Sub-tracks: Everyday Payments & Merchant Checkout / Cross-Border / Walletless & First-Time Onboarding / Split-Recurring-Group.
- REJECTED: generic wallet clones, token launches, prediction/trading bots.

### Common submission rules (README + PDFs)
- Teams 2–4, locked after registration, one submission per team, no late entries.
- Prototype tier (both Web2 tracks): deck + Agent Card + **demo video ≤3 min** (Agentic: one live approval + final report; Bharat: one complete user journey + one failure path) + public GitHub repo with README.
- +10 prototype bonus everywhere.
- PPI opportunities (CSM Technologies) for top Web2 performers.

## Timeline (hard)

| Date | Milestone |
|---|---|
| **2026-12-12 23:59 IST** | Round-1 submission (≈8 days from now) |
| 2027-01-15 10:00 IST | On-site check-in, IIT Bhubaneswar |
| 2027-01-15→17 | 30-hour hackathon + live pitch |

## Unknowns (never silently merged into findings)

- User's team: registered? team name, members, college? Track preference? (blocking for deck authoring)
- Social track PS not in materials.
- Whether Unstop accepts PPTX or requires PDF conversion (PDFs say "Pitch deck (PDF)"; Web3 says "one PPT") — likely convert final to PDF; keep PPTX editable.
- Round-2 judging criteria not provided (only "pitch live: idea, product, business strategy").
