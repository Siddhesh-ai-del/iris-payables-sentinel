---
id: TASK-16
title: 3x demo rehearsals (checklist sign-off)
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-12, TASK-15]
---

# TASK-16 — rehearsals-signoff

## Description
Three consecutive clean rehearsals of the full demo against the video script (plan §4 M4): fresh browser, fresh run, no edits, each ≤3 min. A failed run breaks the streak and the count restarts. This is the gate before the truthfulness pass.

## Requirements
- Run the demo 3× consecutively; each run must include the approval pause (Allow) and the final report.
- Record per-run: start/end time, duration, pass/fail, anomalies.
- Fix any flake found, then restart the consecutive count.
- Checklist sign-off after 3 clean runs.
- User (guide) involvement: the user attends the 3 rehearsals and signs off the checklist (human sign-off — the agent runs and times the demos, the user approves them).

## Expected output
`.eos/logs/rehearsal-checklist.md` (3 signed-off runs)

## Acceptance criteria
- [ ] 3 consecutive clean runs, each ≤3 min
- [ ] Approval pause + final report present in every run
- [ ] User sign-off with timestamps on all 3 runs
- [ ] Anomalies (if any) logged with fixes

## Verification method
(to-be-run checks)
```
test -s .eos/logs/rehearsal-checklist.md   # exit 0
grep -ci "signed" .eos/logs/rehearsal-checklist.md   # ≥3
grep -cE "RUN *[0-9]" .eos/logs/rehearsal-checklist.md   # ≥3
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
