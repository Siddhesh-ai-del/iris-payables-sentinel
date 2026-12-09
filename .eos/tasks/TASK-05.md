---
id: TASK-05
title: Wire Reconciler + Chaser sub-agents
assignee: eos-backend-engineer
parallel: no
dependencies: [TASK-03]
---

# TASK-05 — wire-sub-agents

## Description
Capability 02 (Sub-Agents): two sub-agents with isolated contexts under the root — the ledger dump is digested in Reconciler's context, not the root's; if Reconciler fails, the root keeps the plan and can re-run just that step.

## Requirements
- Sub-A "Reconciler": inputs invoice + PO + GR + `erp.get_ledger_dump()` output; emits structured exception list JSON with evidence pointers (invoice id, PO id, field, values).
- Sub-B "Chaser": inputs exception list + `fixtures/inbox/approver_directory.json`; outputs drafts + recommended resolution per exception (approve-for-payment / hold / return-to-vendor); NEVER calls `inbox.send_email` or `inbox.send_chase` (send is gated at step 6).
- Root agent produces a visible run plan (steps + which sub-agent/tool per step) in chat before execution.
- Sub-agent failure isolation documented (root retains plan on sub-agent error).

## Expected output
`agents/iris-sentinel.json` (sub-agent definitions), `agents/subagents/*.json` if split out, `tests/subagents.test.js`

## Acceptance criteria
- [ ] One chat run shows Reconciler AND Chaser invoked as separate sub-agent contexts
- [ ] Reconciler output validates as JSON exception list covering all 8 invoices
- [ ] Chaser emits only drafts/recommendations — no gated send tool called during triage
- [ ] Run plan visible in chat before any tool call

## Verification method
(to-be-run checks)
```
grep -q "Reconciler" agents/iris-sentinel.json && grep -q "Chaser" agents/iris-sentinel.json   # exit 0
node tests/subagents.test.js   # exit 0 (asserts exception-list JSON shape + coverage of 8 invoices)
# manual chat probe: record transcript showing plan → sub-agent A → sub-agent B
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
partial (closed 2026-12-09 by coordinator from sub-agent report; see report in session log) — mechanism verified from 0.188.0 source (`create_sub_agent`, isolated child threads, failure isolation); Reconciler strict-JSON 8/8 later achieved on cloud model (TASK-06); single-turn chaining unreliable on qwen2.5:7b (4/8) and qwen3:8b (0/8) → cloud pivot approved (model-decision amendment). AC1 PARTIAL (both sub-agents proven in separate runs; sequential single-turn chaining now works on cloud per cloudtest), AC2 PASS shape/coverage, AC3 PARTIAL (send attempted once, gated+denied), AC4 PASS, AC5 PASS (source + observed).
