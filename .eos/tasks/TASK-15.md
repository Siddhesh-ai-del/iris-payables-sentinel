---
id: TASK-15
title: Clean-state setup drill from fresh clone
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-11]
---

# TASK-15 — clean-state-drill

## Description
Prove the README works from a cold start: fresh clone → pinned npx → ollama pull → fixtures → run, using only the documented ≤10 commands. Any undocumented manual step found is a README bug to fix in place.

## Requirements
- Clone the repo to a scratch dir (e.g. `/tmp/opencode/clean-clone`), follow README quick-start VERBATIM.
- Bring up the stack: TrueForge `@truefoundry/trueforge@0.188.0` on `localhost:8790`, mock MCP server, model via `http://localhost:11434/v1`.
- Paste the trigger "Sweep today's AP exceptions"; observe ≥1 MCP tool call + an approval pause.
- Fixtures reset via `scripts/reset-fixtures.sh` as documented.
- Write a drill log with every command + its result; fix README gaps discovered.
- User (guide) involvement: user reviews the drill log and confirms the setup feels judge-reproducible; user approves any README changes.

## Expected output
`.eos/logs/clean-state-drill.md`, README fixes (if gaps found)

## Acceptance criteria
- [x] Fresh clone + README commands alone bring up a working chat turn with ≥1 MCP tool call
- [x] Approval pause observed during the drill
- [x] Zero undocumented manual steps required
- [x] Drill log contains every command + its result
- [ ] User approved the (possibly fixed) README

## Verification method
(to-be-run checks)
```
rm -rf /tmp/opencode/clean-clone && git clone "/home/siddhesh/Projects/Code Relay 5.0" /tmp/opencode/clean-clone   # exit 0
cd /tmp/opencode/clean-clone && bash -c "<README quick-start commands verbatim>"   # each step exit 0
test -s /home/siddhesh/Projects/Code\ Relay\ 5.0/.eos/logs/clean-state-drill.md   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
drill-complete-pending-user-approval — clean-clone drill PASSED with documented deviations (ports 8795/8796, XDG-isolated clone DB, local-fallback model path due to OpenRouter quota, API chat path, gated-tool probe in 15s: ≥1 MCP call + approval pause + DENY, INV-1041 unchanged). Evidence: `.eos/logs/clean-state-drill.md`. README gaps fixed (local-fallback exact commands, second-instance DB note, step-1 local-path note) and fixed block re-verified verbatim on a fresh :8797 instance. AC5 (user approval) outstanding.
