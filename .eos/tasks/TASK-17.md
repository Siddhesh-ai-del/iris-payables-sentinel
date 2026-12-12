---
id: TASK-17
title: Truthfulness pass: deck/card/video vs running demo (H3/R09)
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-13, TASK-14, TASK-16]
---

# TASK-17 — truthfulness-pass

## Description
Final truthfulness sweep (H3/R09, disqualification risk): every factual claim in the deck PDF, Agent Card PDF, and video script must match the running demo; incomplete items must be labeled. Agent performs the claim-by-claim audit; user gives final approval.

## Requirements
- Extract every factual claim from `deck/CodeRelay5_IRIS.pdf`, `AgentCard_IRIS.pdf`, `video/script.md` into a claim table with columns `| # | claim | source | verdict |`, verdict ∈ {`evidence: <pointer>`, `labeled-incomplete`}.
- Each claim verified against a live demo transcript/artifact, or relabeled "stretch / not included".
- Capability-count claims must match reality: exactly 4 core capabilities; Memory/Sandbox labeled stretch-or-not-included.
- Fix discrepancies in deck/card/video and re-export PDFs if changed; list anything unresolved.
- User (guide) involvement: user reviews the audit table and gives final go/no-go approval for the submission package.

## Expected output
`.eos/logs/truthfulness-audit.md`, corrected PDFs if needed (re-exported `deck/CodeRelay5_IRIS.pdf`, `AgentCard_IRIS.pdf`)

## Acceptance criteria
- [ ] Claim table covers deck + card + video script
- [ ] Every row has an evidence pointer or an explicit "labeled-incomplete" verdict
- [ ] Zero claims of capabilities not in the running demo
- [ ] Discrepancies fixed and re-exported, or listed as unresolved
- [ ] User gave final go/no-go approval

## Verification method
(to-be-run checks)
```
test -s .eos/logs/truthfulness-audit.md   # exit 0
awk -F'|' '/^\| *[0-9]+ *\|/ && $5 !~ /evidence|labeled-incomplete/ {c++} END{print c+0}' .eos/logs/truthfulness-audit.md   # 0
pdftotext deck/CodeRelay5_IRIS.pdf - | grep -qi "stretch"   # exit 0
pdftotext AgentCard_IRIS.pdf - | grep -qi "not included\|stretch"   # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
pending
