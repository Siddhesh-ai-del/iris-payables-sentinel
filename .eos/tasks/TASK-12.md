---
id: TASK-12
title: Demo video per §6 script, <=3 min, live approval + report
assignee: eos-frontend-engineer
parallel: no
dependencies: [TASK-08]
---

# TASK-12 — demo-video

## Description
Record/edit the ≤3-min demo video per plan §6 script: one LIVE approval click + the final report; every frame must match the actual running build (H3 — no faked frames). Workflow: agent produces the screen recording + edit; user reviews/approves the cut.

## Requirements
- 7 beats per §6: cold open (mismatch) → trigger → work (ledger + exceptions) → failure + recovery → live approval → final report → close. Total ≤3 min.
- Beat 5 must be a LIVE `erp.release_payment` pause with a real Allow click (show the Deny option too).
- Beat 6 shows the real final report artifact with approval audit trail, timed "read in <2 min".
- Close: capability-map one-liner (4 capabilities) + synthetic-data/no-keys statement.
- Voice-over or caption per beat; no claim the demo doesn't show.
- User (guide) involvement: user reviews and approves the final cut; if the live approval take is unclean, user decides whether to re-shoot (R4 fallback: pause on `inbox.send_email` instead of batch release).

## Expected output
`video/IRIS_demo.mp4`, `video/script.md`

## Acceptance criteria
- [ ] Duration ≤180 s
- [ ] Contains a live approval pause click (not edited in)
- [ ] Contains the final report artifact on screen
- [ ] No frame shows behavior the build can't reproduce
- [ ] All 7 beats present with captions/voice-over
- [ ] User approved the cut

## Verification method
(to-be-run checks)
```
command -v ffprobe   # available (else: sudo apt install ffmpeg)
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 video/IRIS_demo.mp4   # ≤180.000000
test -s video/IRIS_demo.mp4   # exit 0
grep -cE "^\| *[0-9]+" video/script.md   # 7 beats
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
