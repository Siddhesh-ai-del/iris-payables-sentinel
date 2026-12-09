---
id: TASK-11
title: Repo hygiene: README (<=10-command setup), fixtures, agent spec, TrueForge attribution/disclosure, .gitignore key-scan
assignee: eos-backend-engineer
parallel: yes
dependencies: [TASK-03]
---

# TASK-11 — repo-hygiene-readme-disclosure

## Description
Make the repo public-ready (prototype-tier deliverable): clean-room setup in ≤10 commands, TrueForge attribution + pre-existing-project disclosure (hackathon rule), zero keys anywhere. Runs parallel to M2 build; owns README/LICENSE/.gitignore/scripts only.

## Requirements
- README quick start ≤10 commands: `git clone` → `npx @truefoundry/trueforge@0.188.0` → `ollama pull <chosen-model>` → `node mock-mcp/server.js` → open `localhost:8790` → import agent spec → reset-fixtures script → paste trigger.
- `.gitignore` key-scan: no API keys/tokens in any file; any fallback model key strictly env-var; record the scan command + result.
- TrueForge attribution: MIT LICENSE reference + attribution, plus pre-existing-project disclosure section stating what is pre-existing (TrueForge framework, MIT) vs built by the team (mock MCP, fixtures, agent spec, workflow).
- Commit fixtures + agent spec; no floating version tag (`@latest`/`@next`); `@truefoundry/trueforge@0.188.0` pinned.
- `scripts/reset-fixtures.sh` restores fixture state.
- User (guide) involvement: user approves making the repo public (visibility switch is a human action) after the key scan passes.

## Expected output
`README.md`, `.gitignore`, `LICENSE`, `ATTRIBUTION.md` (or README section), `scripts/reset-fixtures.sh`

## Acceptance criteria
- [ ] README setup block ≤10 commands
- [ ] Every command accurate: pin 0.188.0, port 8790, model name matches TASK-01 decision
- [ ] Key scan finds zero matches; scan command + result recorded
- [ ] TrueForge MIT attribution + pre-existing-project disclosure present
- [ ] `scripts/reset-fixtures.sh` exits 0 and restores fixtures
- [ ] User approved public visibility

## Verification method
(to-be-run checks)
```
awk '/^## Quick start/{f=1} f&&/^([0-9]+\.|[-*] )/{n++} END{print n}' README.md   # ≤10
grep -rEn "(sk-[A-Za-z0-9]{20,}|api[_-]?key *[:=] *[\"'][^\"']+)" --exclude-dir=.git .   # expect no matches (exit 1)
grep -rnE "@truefoundry/trueforge@(latest|next|beta)" . --exclude-dir=.git   # expect no match (1)
bash scripts/reset-fixtures.sh; echo $?   # 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
