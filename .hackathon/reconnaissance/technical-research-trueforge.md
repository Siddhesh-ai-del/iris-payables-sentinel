# Research Report — TrueForge Round-1 prototype feasibility

```yaml
question: "Can a 2-4 person team ship a Code Relay 5.0 Round-1 demo agent on TrueForge using 4+ of the 6 core capabilities (Tool Approval compulsory) by 2026-12-12, with free/open-source tooling only?"
decision-informed: "Hackathon Round-1 strategy (Agentic AI & Automation track) — technology feasibility / stack selection"
verdict: "GO — TrueForge satisfies all 6 track capabilities, runs locally with one npx command (smoke-tested HTTP 200), and a 4-capability demo (Tool Approval + Sub-Agents + MCP + Context Engineering) is achievable keyless; Sandbox and Memory work but need free-tier third-party signup (Daytona, Zep)."
confidence: "high"
date: 2026-12-04
researcher: "eos-researcher subagent"
```

## Sub-questions
1. Is the claimed repo (license, activity, install) real and current?
2. Which of the 6 track capabilities map to actual TrueForge features, and how do they work?
3. What is the minimum path to a working local demo with a free model?
4. Does the installed toolchain support it?
5. What are the known frictions (accounts/keys required, breaking changes, version requirements)?

## Findings

### Repository & license
- **Repo exists, MIT licensed, actively maintained** — 6.7k stars, 583 forks, 1,175 commits; MIT badge and LICENSE file in README. — source: https://github.com/truefoundry/trueforge, accessed 2026-12-04.
- **Very high commit recency** — latest commits on the access date itself (2026-12-04, e.g. "Add list_artifacts tool (#1568)" at 13:41 UTC); 68 open PRs, 51 open issues. — source: https://api.github.com/repos/truefoundry/trueforge/commits?per_page=3, accessed 2026-12-04.
- **Repo structure**: pnpm monorepo — `packages/` (trueforge server, trueforge-core, catalogs), `python/trueforge_sdk`, `docs/`, `charts/trueforge` (Helm), `benchmark/`, `Dockerfile`, `docker-compose.yml`, `.nvmrc`, `AGENTS.md`/`CLAUDE.md`. — source: https://github.com/truefoundry/trueforge, accessed 2026-12-04.
- **Install method**: `npx @truefoundry/trueforge@<tag>` (upstream README shows `@latest`; team pins `@truefoundry/trueforge@0.188.0`; local mode, SQLite, port 8790); hosted via Docker Compose / Helm / Railway. npm package `@truefoundry/trueforge` at **v0.188.0, published 2026-12-04T11:47 UTC**, unpacked ~51.5 MB. — source: https://github.com/truefoundry/trueforge#quickstart-with-npx + `npm view @truefoundry/trueforge version time.modified dist.unpackedSize`, run 2026-12-04.
- **Interfaces**: bundled chat UI (browser), HTTP API (OpenAPI at `/openapi.json`), TypeScript SDK `@truefoundry/trueforge-sdk` (npm v0.188.0), Python SDK `trueforge-sdk` (PyPI v0.188.0, requires Python >=3.10), embeddable React UI SDK `@truefoundry/trueforge-ui`. — source: https://github.com/truefoundry/trueforge#documentation + `npm view` + https://pypi.org/pypi/trueforge-sdk/json, all accessed 2026-12-04.

### Capability mapping (6 track capabilities → TrueForge features)
All six exist as documented, first-class features:

| Track capability | TrueForge feature | Key setting |
|---|---|---|
| **Tool Approval** (compulsory) | Tool approval / human checkpoints — pauses before gated tool calls, Allow/Deny in chat UI | `require_approval_for_tools` (default `["@write","@destructive"]`; supports `@all`, `@write`, `@destructive`, literal tool names) |
| **Sub-Agents** | Dynamic sub-agents — parallel subagents with isolated contexts, results merged to root | `config.dynamic_sub_agents.enabled` (default true) |
| **Memory** | Long-term per-user memory via `memory_search` / `memory_add` tools | `config.memory.enabled` (default false; needs provider) |
| **Context Engineering** | Deferred tool loading, progressive-disclosure skills, Code Mode, large-result offloading, compaction | `config.context_management` (compaction default on at 80% of context) |
| **MCP Tools & Skills** | Remote MCP servers (catalog + custom URL, header/OAuth auth); git-backed `SKILL.md` packs | Settings → Connectors / Settings → Skills |
| **Sandboxed Code Execution** | "Sandbox as tool" — Daytona-isolated code/files/shell, provisioned on demand | `config.sandbox.enabled` + `environment_name` (required) |

- Sources: https://trueforge.dev/create-agent/overview.md, https://trueforge.dev/key-features/overview.md, https://trueforge.dev/skills.md, https://trueforge.dev/sandbox.md, https://trueforge.dev/memory.md, accessed 2026-12-04.

### Tool Approval — concrete behavior (compulsory capability)
- **UI**: chat pauses on a sensitive tool call showing tool name + arguments with **Allow / Deny** buttons (docs screenshot "hitl.png"); shield icon per tool in Select MCP Tools toggles approval; grouped "Approval required" switches for Other/Destructive actions. — source: https://trueforge.dev/create-agent/overview.md#tool-approval, accessed 2026-12-04.
- **API**: agent spec field `mcp_servers[].require_approval_for_tools`; paused turns emit `tool.approval_required` events, and since **0.185.0 (Nov 2026)** the turn pauses in place (`turn.update` with `status: "paused"`) and is answered via `POST /turns/{turn_id}/events` with `user.tool_approval` (`{status:"allow"|"deny"}`) on the **same turn**. — sources: https://trueforge.dev/create-agent/overview.md#tool-approval (spec default `["@write","@destructive"]`), https://trueforge.dev/announcements/turn-lifecycle-0-185-0.md, accessed 2026-12-04.
- **Caveat**: `@write`/`@destructive` only match tools the MCP server has labeled; unlabeled tools run unapproved — gate by literal name or use `[" @all "]`. — source: https://trueforge.dev/create-agent/overview.md#tool-approval, accessed 2026-12-04.

### Sandbox (Daytona) — accounts/keys
- **Daytona is the only supported sandbox provider today**; local sandbox execution is roadmap-only ("Local sandbox execution — planned"). Requires a **Daytona API key** with scopes `write:sandboxes`, `write:snapshots`, `manage:secrets`. — sources: https://trueforge.dev/sandbox.md, https://trueforge.dev/roadmap.md, accessed 2026-12-04.
- **Daytona pricing**: "Build for free, pay as you scale"; free trial **no credit card required**; **$200 free compute included**; usage $0.0504/vCPU-h + $0.0162/GiB-h + storage. A demo's on-demand sandboxes (1 vCPU/1 GiB default env) should stay well inside free credit — but it is an external account, not keyless. — source: https://www.daytona.io/pricing, accessed 2026-12-04.
- **Skills and Code Mode require the sandbox**; sandbox is off by default per agent; `environment_name` is **required** when enabled (reserved env `trueforge-sandbox-env` auto-created). — source: https://trueforge.dev/sandbox.md, accessed 2026-12-04.

### MCP servers & Skills
- **MCP**: remote servers only (URL), catalog shipped in `packages/trueforge/catalog/mcp-catalog.yaml` (Linear, Notion, Sentry, DeepWiki, **Exa — no auth**, GitHub (PAT header), Tavily, Supabase, Stripe, Jira/Confluence, etc.). Auth types: none / header / OAuth DCR with in-chat Connect button. Custom servers added by URL. — sources: https://trueforge.dev/mcp-servers.md, https://raw.githubusercontent.com/truefoundry/trueforge/main/packages/trueforge/catalog/mcp-catalog.yaml, accessed 2026-12-04.
- **Keyless MCP options exist**: Exa (`https://mcp.exa.ai/mcp`, no auth), `you` (`https://api.you.com/mcp?profile=free` — "Keyless free profile"), Keenable ("Keyless"). — source: mcp-catalog.yaml (same URL), accessed 2026-12-04.
- **Skills**: directory in a git repo rooted at `SKILL.md` with YAML frontmatter (`name`, `description`) + markdown body + optional `references/` and `scripts/`; progressive disclosure (description only in context, body loaded on demand in sandbox at `/opt/tfy/skills/{name}`); registered from catalog or any public GitHub/GitLab URL with optional pin to tag/SHA. Shipped catalog includes Anthropic `skill-creator`, `web-artifacts-builder`, `mcp-builder`, `jupyter-notebook`, etc. — sources: https://trueforge.dev/skills.md, https://raw.githubusercontent.com/truefoundry/trueforge/main/packages/trueforge/catalog/skill-catalog.yaml, accessed 2026-12-04.

### Models — free/local options
- Catalog providers: openai, anthropic, google-gemini, fireworks, together, moonshot, zai, alibaba — plus **`custom` = any OpenAI-compatible endpoint, explicitly documented for "vLLM, Ollama, a corporate gateway"** with base URL + optional API key + model IDs. — source: https://trueforge.dev/models.md, accessed 2026-12-04.
- Therefore a fully **keyless model path exists**: local Ollama (installed, see Environment checks) via custom provider `http://localhost:11434/v1`. Alternative free-tier paths (Gemini free tier via Google AI Studio key) are plausible but not verified against TrueForge docs — see Unknowns.
- Built-in web search (`web_search`/`web_fetch`) needs a **Parallel API key**; the quickstart instead connects **Exa MCP with no authentication** as the keyless path. — sources: https://trueforge.dev/web-search.md, https://trueforge.dev/quickstart.md, accessed 2026-12-04.

### Memory — provider constraint
- **Only one memory provider is shipped: `zep`** (memory-catalog.yaml contains a single entry). Requires a Zep API key; Zep Cloud unless a self-hosted server URL is set. — sources: https://trueforge.dev/memory.md, https://raw.githubusercontent.com/truefoundry/trueforge/main/packages/trueforge/catalog/memory-catalog.yaml, accessed 2026-12-04.
- Zep has a **free plan: 10,000 credits/month**, 2 projects, no rollover — "Prototyping? Start free". — source: https://www.getzep.com/pricing, accessed 2026-12-04.

### Minimum viable path to a working demo (exact commands)
1. `npx @truefoundry/trueforge@<tag>` → open http://localhost:8790 (Node ≥22.14; local mode = SQLite, no Docker, no login). Upstream prints `@latest`; team pins `@truefoundry/trueforge@0.188.0`. — source: https://trueforge.dev/quickstart.md, accessed 2026-12-04.
2. **Model**: Settings → Models → add `custom` provider: name `ollama`, base URL `http://localhost:11434/v1`, model ID of a pulled Ollama model (API key optional). — source: https://trueforge.dev/models.md, accessed 2026-12-04.
3. **MCP**: Settings → Connectors → connect **Exa** (no auth) — gives the agent web tools. — source: https://trueforge.dev/quickstart.md, accessed 2026-12-04.
4. **Tool Approval** (compulsory): in Select MCP Tools, shield the tools you want gated, or via agent spec set `require_approval_for_tools: ["@all"]` on the MCP server entry. — source: https://trueforge.dev/create-agent/overview.md, accessed 2026-12-04.
5. **Sub-agents + Context engineering**: Runtime Config — "Dynamic sub-agents" and "Context compaction" are **on by default**; nothing to configure. — source: https://trueforge.dev/create-agent/overview.md, accessed 2026-12-04.
6. **Skill**: Settings → Skills → enable a built-in (e.g. `web-artifacts-builder`) — requires enabling the sandbox (Daytona key). — source: https://trueforge.dev/quickstart.md, accessed 2026-12-04.
7. **Save Agent** → chat-test → demo. Optional automation: `@truefoundry/trueforge-sdk` streaming turns.

**Live smoke test (this environment)**: `npx --yes @truefoundry/trueforge@<then-latest> --port 8799` started and served `HTTP 200` on `http://localhost:8799/` with API routes responding — command run 2026-12-04 (local run, read-only verification).

### Known friction
- **Breaking change 0.185.0 (Nov 2026)**: paused-turn lifecycle changed for SDK clients answering approvals/questions/MCP sign-in (`POST /turns` input now must be `user.message` only; approvals go to `POST /turns/{id}/events`). Bundled chat UI unaffected; SDK snippets in older blogs/tutorials are wrong. Release cadence is fast (0.185.0 → 0.188.0 within weeks), so pin versions. — source: https://trueforge.dev/announcements/turn-lifecycle-0-185-0.md, accessed 2026-12-04.
- **Node.js ≥ 22.14 required** (badge + quickstart); env has v26.13.1 ✓. Python SDK needs ≥3.10; env has 3.14.10 ✓ (untested against TrueForge). — sources: https://github.com/truefoundry/trueforge, https://trueforge.dev/quickstart.md, PyPI metadata — accessed 2026-12-04.
- **Docker only needed for hosted mode**; local npx mode needs no Docker (smoke-tested). Dev-from-source uses pnpm workspaces (pnpm-lock.yaml). — sources: https://trueforge.dev/quickstart.md, repo root — accessed 2026-12-04.
- **npx package is ~51.5 MB unpacked** with deprecated OpenTelemetry transitive deps (npm warnings observed during install; harmless). — source: `npm view` + npx smoke test, run 2026-12-04.
- **Local mode is explicitly non-production**: no auth, SQLite file, keep on localhost. Fine for hackathon demo. — source: https://github.com/truefoundry/trueforge, accessed 2026-12-04.
- **Only remote (URL) MCP servers** — no stdio/local MCP transport documented; a local MCP server must be wrapped behind an HTTP URL (e.g. `mcp-remote` or a small proxy). — source: https://trueforge.dev/mcp-servers.md (says "remote URL" throughout), accessed 2026-12-04. (Absence of stdio support is inference from docs wording — see Unknowns.)

## Alternatives compared
| Option | Fit (4+ capabilities, Tool Approval) | Maintenance | License | Install cost | Verdict |
|---|---|---|---|---|---|
| **TrueForge (track-mandated)** | 6/6 capabilities documented; UI+SDK+API | Very active (commits same-day), but fast-moving (breaking change Nov 2026) | MIT | `npx` one-liner; Daytona+Zep free tiers optional | **Primary** — required by track anyway |
| TrueForge without sandbox (4-cap plan) | Tool Approval + Sub-Agents + MCP + Context Engineering, no external accounts | same | MIT | Zero keys (Ollama model) | **Safest Round-1 core**; add Sandbox/Memory as stretch |
| Hosted TrueForge (Docker Compose) | Same features, Postgres+Redis | Docker required | MIT | `docker compose up --build` | Overkill for Round 1; consider for Round 2 team sharing |

## Environment checks
| Claim | Check run | Result |
|---|---|---|
| Node ≥ 22.14 required | `node --version` | **v26.13.1 — PASS** |
| npm available | `npm --version` | 12.2.3 |
| Python ≥ 3.10 (SDK) | `python3 --version` | 3.14.10 — meets requirement (untested vs SDK) |
| git available (skills are git-backed) | `git --version` | 2.56.1 |
| Docker (hosted mode only) | `docker --version` | Docker 29.10.1 — available, not needed for local mode |
| Ollama present (free model path) | `ollama --version` | 0.32.1; daemon reachable at :11434 (HTTP 200) but **0 models pulled** — must `ollama pull <model>` first |
| TrueForge actually runs locally | `npx --yes @truefoundry/trueforge@<then-latest> --port 8799` + `curl localhost:8799` | **HTTP 200**, API routes serving — PASS (2026-12-04) |

## Unknowns
- **Whether TrueForge's `custom` provider works against Ollama end-to-end** (tool-calling fidelity with a given local model) — documented as supported for Ollama, but not exercised in this read-only research; requires pulling a model and a live chat test.
- **Free-tier cloud model suitability** (Google Gemini free tier, etc.): docs list the providers but not their free-tier terms; not verified. Rate limits could affect a live demo.
- **stdio/local MCP support**: docs consistently say "remote URL"; whether a local stdio MCP can be registered is unverified (would need source inspection).
- **Daytona free credit sufficiency under demo load** — $200 credit is generous for 1-vCPU sandboxes, but snapshot build times and idle-archive behavior during the demo are untested.
- **Zep free plan (10k credits/mo) adequacy** — untested; credits scale with episode size.
- **Actual skill/sandbox first-run latency** (snapshot bake time on first use) — unmeasured; could be slow in a live demo if not pre-warmed.
- **Round-1 submission format specifics** (what artifact counts as "design + optional working prototype") — not researched here; see evaluation-criteria.md.

## Recommendations (ranked by evidence strength)
1. **GO on TrueForge for Round 1 — highest confidence.** Evidence: repo verified live (MIT, 6.7k stars, same-day commits), local run smoke-tested HTTP 200 on this machine, all 6 track capabilities documented as first-class settings. The track mandates TrueForge anyway; the research removes feasibility doubt. *(Decision: proceed with stack.)*
2. **Plan the core demo around 4 keyless capabilities: Tool Approval + Sub-Agents + MCP Tools (Exa, no auth) + Context Engineering.** Evidence: all four are default-on or need zero external accounts; Tool Approval needs only a shield toggle or `require_approval_for_tools: ["@all"]`. This guarantees the compulsory capability plus the 4-capability minimum with zero paid keys. *(Decision: de-risks the 2026-12-12 deadline.)*
3. **Add Sandboxed Code Execution (Daytona) and a built-in Skill as stretch, using Daytona's no-credit-card free trial.** Evidence: Daytona is the only provider, signup is free with $200 credit (daytona.io/pricing); skills require the sandbox, so these two move together. Pre-warm the `trueforge-sandbox-env` snapshot before demo day (first bake latency unmeasured). *(Decision: scope Round-1 stretch vs. Round-2.)*
4. **Use local Ollama as the default model for the demo build loop, with a free-tier cloud model as fallback.** Evidence: `custom` OpenAI-compatible provider explicitly supports Ollama (docs); Ollama 0.32.1 is installed and its daemon is reachable — but has **no models pulled**, so pull one early and validate tool-calling quality first (Unknown #1). *(Decision: model strategy; do this on day 1.)*
5. **Pin `@truefoundry/trueforge` and `@truefoundry/trueforge-sdk` to an exact version (currently 0.188.0) and use only current docs.** Evidence: breaking change in 0.185.0 (Nov 2026) changed the approval-pause protocol; releases are weekly-ish. Avoid third-party tutorials. *(Decision: prevents mid-build breakage.)*
6. **Treat Memory (Zep free tier, 10k credits/mo) as optional fifth capability.** Evidence: only provider shipped is Zep, which has a free plan; works but adds an external dependency. Do it only if the first four are stable. *(Decision: scope control.)*
