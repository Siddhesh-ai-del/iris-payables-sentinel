# Attribution and disclosure — IRIS Payables Sentinel (Team IRIS)

This file records what is pre-existing/third-party, what Team IRIS built in
this repository, and the key-scan result for TASK-11 (2026-12-09). It is the
project's pre-existing-project disclosure for Code Relay 5.0.

## TrueForge — pre-existing framework, used not authored

TrueForge is an MIT-licensed open-source agent harness authored by
TrueFoundry. This project uses it as the agent runtime; Team IRIS did not
author TrueForge.

- Package (pinned, never the floating latest tag):
  `@truefoundry/trueforge@0.188.0`
- Verified 2026-12-09 with `npm view @truefoundry/trueforge@0.188.0 license
  repository.url version`, which returned `license = 'MIT'`,
  `version = '0.188.0'`, and repository
  `git+https://github.com/truefoundry/trueforge.git`.
- MIT licence reference: the upstream TrueForge repository (above) carries
  the MIT licence for TrueForge itself. `[UNVERIFIED]` — the full upstream
  licence text was not copied into this repository or fetched as a file in
  this task; only the npm-package licence metadata above was verified.
- The root `LICENSE` in this repository is Team IRIS's own MIT licence for
  this repository's team-authored code. It does not relicense TrueForge.

## Other pre-existing tools and model used (not authored by Team IRIS)

- Ollama local model runtime and the `qwen2.5:7b` model (pulled with
  `ollama pull qwen2.5:7b`; selected in
  `.hackathon/decisions/model-decision.md`): used as the local model, not
  authored by Team IRIS. The model's licence terms are `[UNVERIFIED]` here —
  no model licence file is present in this repository, and none is claimed.
- Node.js, `git`, `curl`, and `python3`: used as local tooling only (the
  mock MCP server itself has zero npm dependencies; see `mock-mcp/README.md`).

## Built by Team IRIS in this repository

Claimed only for files present/tracked in this repo (`git ls-files`):

- `mock-mcp/` — mock MCP-over-HTTP server (ERP/inbox/goods-receipt sheet)
  with synthetic fixtures behind it, combined `/mcp` mount plus per-server
  mounts.
- `fixtures/` — synthetic AP fixtures (invoices, purchase orders, a large
  historical ledger, invoice emails, approver directory, chase threads,
  goods receipts) and `fixtures/expected/exceptions.json` ground truth.
  All data is synthetic; no real money, email, or external systems exist.
- `agent/iris-payables-sentinel.json` — agent spec (fixed model
  `ollama-local/qwen25-7b`, combined `iris-mock` MCP server with preloaded
  dotted tool names, literal-name approval gates) and
  `agent/create-agent.sh`, which registers that MCP server and
  creates/updates the agent.
- `docs/local-run-notes.md` — recorded local run commands and evidence.
- `deck/` — skeleton deck and its build script.
- `scripts/reset-fixtures.sh`, and the project sections appended to
  `README.md` plus this file and `LICENSE` (TASK-11).

## Event materials (not team-authored project code)

The top part of the root `README.md` is the original Code Relay 5.0
competition instructions and is preserved unchanged; project sections were
appended below it. Competition PDFs/PPTX files present in the local checkout
root were untracked (`git status`) when TASK-11 ran and are not claimed as
Team IRIS work or as part of the delivered project code.

## Key scan record (TASK-11, 2026-12-09)

Verbatim scan command:

```bash
grep -rEn "(sk-[A-Za-z0-9]{20,}|api[_-]?key *[:=] *[\"'][^\"']+)" --exclude-dir=.git .
```

Result on this checkout: no matches (the command produced no output and
exited 1, i.e. "no lines selected"). A binary-safe variant
(`grep -rInI -E ...` with the same pattern) also produced no matches
(exit 1). No API key values were found, and none are printed in this file.
The local demo path needs no keys: Ollama is keyless and the mock MCP is on
localhost with no credentials.

Floating-tag scan: a repo-wide search for the pinned TrueForge package with
a floating tag still matches pre-existing strings in non-owned task and
reconnaissance documents (`.eos/tasks/TASK-01.md`, `.eos/tasks/TASK-11.md`,
`.hackathon/reconnaissance/technical-research-trueforge.md`). TASK-11 does
not own those directories and did not modify them; the owned files added by
TASK-11 (`README.md` project sections, `LICENSE`, `ATTRIBUTION.md`,
`.gitignore`, `scripts/`) contain no such string. This residual is reported
open rather than fixed by editing another owner's files.
