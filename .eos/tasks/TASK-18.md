---
id: TASK-18
title: Unstop submission package; upload by 21:00 IST Dec 12
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-17]
---

# TASK-18 — unstop-submission

## Description
Assemble and submit the Round-1 package: deck PDF, Agent Card PDF, video, repo link. Target upload 21:00 IST Dec 12 — a 2-hour buffer before the 23:59 IST hard deadline (plan §4 M4). Agent assembles + verifies; the upload itself needs the user's Unstop account.

## Requirements
- Package: `deck/CodeRelay5_IRIS.pdf`, `AgentCard_IRIS.pdf`, `video/IRIS_demo.mp4`, public repo URL — all post-TASK-17 approved versions.
- Upload target: 21:00 IST 2026-12-12; hard deadline 23:59 IST 2026-12-12.
- Verify the upload (confirmation page/screenshot) and record timestamp + receipt before closing.
- Write post-submit notes for Round-2 handoff.
- User (guide) involvement: the user performs the Unstop upload (login required) or approves the agent's prepared package for upload; user confirms the on-screen receipt so the timestamp can be recorded.

## Expected output
`.eos/logs/submission-receipt.md` (timestamp + screenshot path), `ROUND2_HANDOFF.md`, staged package dir `submission/` (copies of the 4 artifacts)

## Acceptance criteria
- [ ] All 4 artifacts staged in `submission/` and byte-identical to approved versions
- [ ] Upload confirmation recorded with timestamp ≤21:00 IST Dec 12
- [ ] Receipt/screenshot saved and referenced
- [ ] Round-2 handoff notes written
- [ ] User confirmed the on-screen submission receipt

## Verification method
(to-be-run checks)
```
ls -la submission/CodeRelay5_IRIS.pdf submission/AgentCard_IRIS.pdf submission/IRIS_demo.mp4   # all present
cmp submission/CodeRelay5_IRIS.pdf deck/CodeRelay5_IRIS.pdf; echo $?   # 0
test -f .eos/logs/submission-receipt.md   # exit 0
grep -E "2026-12-12 *(T|) *(0[0-9]|1[0-9]|2[01]):" .eos/logs/submission-receipt.md   # timestamp ≤21:00
test -f ROUND2_HANDOFF.md   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
