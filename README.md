# IRIS Payables Sentinel

[![License: MIT](https://img.shields.io/badge/license-MIT-0F172A?style=for-the-badge&labelColor=0F172A&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Status: hackathon prototype](https://img.shields.io/badge/status-hackathon%20prototype-0F172A?style=for-the-badge&labelColor=0F172A&logo=rocket&logoColor=white)](#project-status)
[![Platform: TrueForge 0.188.0](https://img.shields.io/badge/platform-TrueForge%200.188.0-0F172A?style=for-the-badge&labelColor=0F172A&logo=gnubash&logoColor=white)](#architecture)
[![Language: JavaScript](https://img.shields.io/badge/language-JavaScript-0F172A?style=for-the-badge&labelColor=0F172A&logo=javascript&logoColor=white)](#repository-layout)

**An Accounts Payable exception-sweep agent that reconciles invoices against purchase orders and goods receipts, drafts the chase, and stops for human approval before money moves or mail leaves.**

## Overview

IRIS Payables Sentinel is an agent job built on TrueForge. Given a synthetic batch of invoices, purchase orders, goods receipts and a deliberately large ledger, it performs a three-way match, classifies every exception, drafts the chase to the right approver, and pauses for a human Allow or Deny before it releases a payment or sends any message.

It runs against a zero-dependency mock MCP server. No real ERP, mailbox, money or external system is involved.

Working today in the Round 1 prototype:

- Three-way match across invoice, purchase order and goods receipt, with duplicate detection against the ledger.
- Exception classification: clean, quantity mismatch, price variance, missing goods receipt, duplicate.
- Chase drafting with approver resolution from a directory. Sending is gated.
- Literal-name approval gates on `erp.release_payment`, `inbox.send_email` and `inbox.send_chase`.
- Reconciler and Chaser sub-agents, each with an isolated context.
- A final report artifact designed to be read in under two minutes.

| Principle | What it means in practice |
|---|---|
| Synthetic data only | Fixtures are invented, and mock tools mutate in-memory state only. Never point this agent at real AP data. |
| Approval before irreversible action | Payment release and outbound mail stop for a human Allow or Deny. |
| Evidence over assertion | Report rows trace back to captured tool results; fields that were not captured are marked `[not captured]`. |
| Reproducible local stack | The mock uses only Node's standard library, and the harness is pinned to TrueForge 0.188.0. |

## Why IRIS Payables Sentinel

Accounts Payable teams lose time to the same loop: an invoice arrives, it does not match the purchase order or the goods receipt, and someone has to work out what is wrong, who owns it, and whether it is safe to pay. That work is:

- **Cross-system.** The invoice, purchase order, goods receipt and approver directory live in different places.
- **Repetitive but not uniform.** Quantity mismatches, price variances, missing receipts and duplicates each need different handling.
- **Irreversible at the end.** Releasing a payment or emailing a vendor cannot be taken back.

A general chat assistant can answer questions about that data, but it does not own the job. IRIS Payables Sentinel is scoped as one job with a gate at the end: sweep the batch, explain every exception, draft the chase, and stop before money or mail moves.

## Planned capabilities

> None of these are shipped yet.

- Embeddable product UI using `@truefoundry/trueforge-ui`, so the demo reads as this product rather than the harness.
- Persistent memory of prior exception outcomes and approver response times, to prioritise the next chase.
- Sandboxed code execution for reconciliation arithmetic.
- Hosted deployment with multi-user authentication.
- Real ERP and mailbox connectors behind the same tool contract.

## Project status

**Hackathon prototype, not production software.** The project was built for Code Relay 5.0 (Web2 Agentic AI track), whose Round 1 deadline was 12 December 2026. No release is tagged and nothing is published to a package registry. Interfaces, fixtures and file layout may change without notice.

Round 1 artifacts in this repository: the pitch deck under `deck/`, the Agent Card under `agentcard/`, the demo video at `submission/IRIS_demo.mp4`, and captured run reports under `reports/`.

### Roadmap

| Phase | Scope | Status |
|---|---|---|
| Round 1 | Mock MCP stack, three-way match, approval gates, sub-agents, report artifact | Implemented (prototype) |
| Round 1 stretch | Memory (Zep), sandboxed execution (Daytona), Exa MCP | Not included |
| Round 2 | Embeddable UI, hosted mode, deeper failure drills | Planned |
| Production | Real ERP adapters, authentication, durable audit storage, deployment hardening | Planned |

## Installation

No packaged release exists yet. The prototype runs from source.

Prerequisites: Node.js 18 or newer, `git`, `curl`, `python3`, and an OpenRouter API key for the cloud model. Ollama with `qwen2.5:7b` is optional for the local fallback. TrueForge itself runs through `npx`.

```bash
git clone https://github.com/Siddhesh-ai-del/iris-payables-sentinel.git
cd iris-payables-sentinel
export OPENROUTER_API_KEY=...                      # never commit this
export OUTBOUND_URL_ALLOWED_HOSTS='["localhost","openrouter.ai"]'
npx --yes @truefoundry/trueforge@0.188.0 --port 8790   # terminal 1
node mock-mcp/server.js                               # terminal 2
bash agent/register-openrouter.sh
bash agent/create-agent.sh
```

Then open `http://localhost:8790`, select `iris-payables-sentinel`, and send `Sweep today's AP exceptions`.

No install step is needed for the mock server itself: it has zero npm dependencies. Exact commands, ports and recorded evidence are in [docs/local-run-notes.md](docs/local-run-notes.md). Mock endpoints and tool names are in [mock-mcp/README.md](mock-mcp/README.md).

## Architecture

The Round 1 run flow:

```mermaid
flowchart TD
    CHAT["TrueForge chat UI<br/>localhost:8790"]

    subgraph AGENT["Agent runtime"]
        ROOT["IRIS Payables Sentinel<br/>root agent"]
        REC["Reconciler sub-agent<br/>three-way match and classification"]
        CHA["Chaser sub-agent<br/>policy, approver and draft"]
        GATE{"Approval gate<br/>literal tool names"}
        REPORT["Report artifact<br/>readable in under 2 minutes"]
    end

    subgraph MOCK["Mock MCP over HTTP - localhost:8791"]
        ERP["/mcp/erp<br/>purchase orders, ledger, payment release"]
        INBOX["/mcp/inbox<br/>invoices, threads, draft reply, send"]
        SHEET["/mcp/sheet<br/>goods receipts"]
    end

    CHAT --> ROOT
    ROOT -->|create_sub_agent| REC
    ROOT -->|create_sub_agent| CHA
    REC --> ERP
    REC --> SHEET
    CHA --> INBOX
    ROOT --> GATE
    GATE -->|Allow| ACTION["Release payment<br/>Send email or chase"]
    GATE -->|Deny| BLOCKED["Action blocked<br/>recorded in report"]
    ACTION --> REPORT
    BLOCKED --> REPORT
```

Where the approval boundary sits:

```mermaid
flowchart LR
    PAY["erp.release_payment"] --> GATE{"Human Allow or Deny"}
    MAIL["inbox.send_email"] --> GATE
    CHASE["inbox.send_chase"] --> GATE
    GATE -->|Allow| EFFECT["Mock in-memory effect"]
    GATE -->|Deny| NOOP["No effect, recorded in report"]
    READ["get_* and list_* tools"] --> DIRECT["Direct tool result"]
    DRAFT["inbox.draft_reply"] --> DIRECT
```

- **Runtime:** TrueForge 0.188.0 (MIT, by TrueFoundry), pinned exactly.
- **Models:** `openrouter/nemotron-3-ultra-free` as the cloud primary; `ollama-local/qwen25-7b` as the local fallback.
- **Tool surface:** one zero-dependency Node mock MCP server, with a combined `/mcp` mount and per-server mounts.
- **State:** in memory only. Restarting the mock resets it, and there is no reset endpoint by design.

All data is synthetic. Prompts and tool results leave the machine only on the cloud model path.

## Repository layout

```
.
├── agent/            # agent spec and TrueForge registration scripts
├── agents/           # root agent and sub-agent specs
├── mock-mcp/         # zero-dependency mock MCP server and probe
├── fixtures/         # synthetic AP data and expected exceptions
├── reconciler/       # three-way match and classification logic
├── harness/          # report generation
├── tests/            # zero-dependency Node test suite
├── scripts/          # fixture reset
├── docs/             # local run notes and documentation index
├── reports/          # captured run reports
├── deck/             # pitch deck, template build scripts, final PDF
├── poster/           # Agent Card poster sources and renders
├── agentcard/        # Agent Card builder and consistency checklist
├── submission/       # packaged Round 1 deliverables (PDFs, demo video)
├── .hackathon/       # design record: plan, reconnaissance, decisions
├── ATTRIBUTION.md    # third-party disclosure
└── LICENSE           # MIT, Team IRIS
```

Directory listings are intentionally shallow; each folder's own README or files describe the rest.

## Contributing

Bug reports, feature ideas and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first, and note that every participant is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Report vulnerabilities privately through GitHub Security Advisories. Do not open a public issue. See [SECURITY.md](SECURITY.md) for scope and what the project guarantees.

## Support

Questions, setup help and discussion channels are listed in [SUPPORT.md](SUPPORT.md). There is no SLA at this stage.

## License

Released under the MIT License. See [LICENSE](LICENSE) for the full text, and [ATTRIBUTION.md](ATTRIBUTION.md) for third-party components.
