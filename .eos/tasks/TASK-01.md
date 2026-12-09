---
id: TASK-01
title: Pin TrueForge 0.188.0, run local, pull Ollama model, validate tool-calling; record model decision
assignee: eos-backend-engineer
parallel: no
dependencies: []
---

# TASK-01 — foundation-model-tool-calling

## Description
Burns down risk R1 (tool-calling fidelity — research Unknown #1) as the first M1 task. NOTE: the coordinator has already started pulling `qwen2.5:7b`; this task VALIDATES that model end-to-end and only tests other candidates if fidelity is poor. Workflow: agent implements, user (guide) approves the decision record at the M1 checkpoint.

## Requirements
- Run TrueForge pinned exactly `@truefoundry/trueforge@0.188.0` (never `@latest` — R3), chat UI at `http://localhost:8790`.
- Configure the model as TrueForge `custom` OpenAI-compatible provider, base URL `http://localhost:11434/v1`, keyless.
- Validate tool-calling fidelity end-to-end: a chat turn where the model emits a well-formed MCP tool call and the result is used in the answer (use a mock MCP tool once TASK-02 is up; otherwise note which tool was used and why).
- If fidelity is poor: pull and test candidates (`qwen3:8b`, `qwen2.5:14b-instruct`), pick by measured tool-call fidelity, not vibes.
- Record the model decision WITH evidence (pass/fail transcripts) in `.hackathon/decisions/model-decision.md`.
- Decision gate: Dec 10 12:00 IST — if local fails validation, switch to free-tier cloud fallback (key via env var only, never committed).
- User (guide) involvement: user approves the model decision; if the fallback path is taken, the user creates the free-tier account (e.g. Google AI Studio Gemini key — only the user can sign up) and provides it as an env var.

## Expected output
- `.hackathon/decisions/model-decision.md` — "model: X, why", evidence excerpts
- `docs/local-run-notes.md` — exact start commands, provider config, observed behavior

## Acceptance criteria
- [ ] No floating version tag (`@latest`/`@next`); only `@truefoundry/trueforge@0.188.0` pinned
- [x] Chat UI answers HTTP 200 on `http://localhost:8790`
- [x] Model reachable via `http://localhost:11434/v1` and listed by Ollama
- [x] ≥1 recorded chat turn with a successful MCP tool call + correct derived answer
- [x] Model decision with evidence written before Dec 10 12:00 IST (local pass OR fallback switch)

## Verification method
(to-be-run checks — none claimed as executed)
```
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8790/          # expect 200
curl -s http://localhost:11434/v1/models | grep -o '"name":"[^"]*"'       # expect chosen model (qwen2.5:7b)
grep -rnE "@truefoundry/trueforge@(latest|next|beta)" . --exclude-dir=.git   # expect no match (1); @0.188.0 pinned OK
test -f .hackathon/decisions/model-decision.md                            # exit 0
```

## Report format for the assigned agent
changed files · commands run w/ results · unresolved problems · AC confirmations

## Status
done — 2026-12-09 ~15:19 IST (guide approval of the decision record still pending at M1 checkpoint)

Model decision: **keep local `qwen2.5:7b`** via keyless TrueForge custom provider
`ollama-local/qwen25-7b` (`http://localhost:11434/v1`); no cloud fallback, no other
candidates pulled (first-try passes; `qwen3:8b`/`qwen2.5:14b-instruct` are the escalation
order if TASK-03+ multi-step fidelity fails). Evidence: `.hackathon/decisions/model-decision.md`;
commands: `docs/local-run-notes.md`. Condition for TASK-03: agent spec MUST use
`preload: true`/`preload_tools` — deferred discovery failed with this model (missing tool
arguments in the `call_tool` meta-call; see decision §4).

AC verification (command → result):
- Chat UI 200: `curl … http://localhost:8790/` → `200` ✓
- Model reachable/listed: `curl http://localhost:11434/v1/models` → `qwen2.5:7b`;
  `/api/tags` → capabilities `completion, tools`, ctx 32768 ✓
- MCP tool turn: TASK-02 mock turn `01m9d395we0sqrj4516k24qakp` (`erp.get_purchase_order`
  PO-501 → "Acme Office Supplies Ltd", $1200, matches direct ground-truth call) +
  corroborating probe-MCP turn `01m9d36x0e3d574jnp0pkbpak8` (739,201 INR) +
  direct-Ollama tool probe PASS ✓
- Decision before Dec 10 12:00 IST: written 2026-12-09, local pass ✓
- No floating-latest-tag in any TASK-01-owned file/command (pinned `0.188.0` used; grep of
  owned files → no match). Repo-wide grep still hits pre-existing mentions outside my ownership
  (recon research doc quoting upstream, TASK-11 manifest, this file's own AC/verification text) —
  left untouched per R03; checkbox intentionally left unchecked for that literal repo-wide reading.

Unresolved / handoffs (non-blocking): (1) Exa MCP blocked by the running server's
`OUTBOUND_URL_ALLOWED_HOSTS=['localhost']` (400 on register; direct Exa reachable) — server
owner must restart TrueForge with the allowlist extended to use Exa; localhost demo path unaffected.
(2) Approval-pause, multi-tool, sub-agent and large-ledger behaviour unvalidated here (TASK-03/05/09).
(3) Test MCP registrations deleted, provider registration left in place; TrueForge/model/mock servers left running.

## Amendment 2026-12-09 — cloud pivot (append-only)

The original TASK-01 validated the local path (`qwen2.5:7b` via
`ollama-local/qwen25-7b`, first-try tool-calling PASS; evidence and checked
boxes above retained unchanged). After later multi-step/sub-agent testing on
the cloud model (evidence: `/tmp/opencode/cloudtest/report.md`; Reconciler
8/8 twice, chaining and approval-deny verified on the cloud model), the user
approved (R08) switching the live `iris-payables-sentinel` primary model to
`openrouter/nemotron-3-ultra-free`, keeping `ollama-local/qwen25-7b` as the
local fallback agent (`iris-payables-sentinel-local-fallback`). Full rationale,
evidence, and conditions: `.hackathon/decisions/model-decision.md`,
section "Amendment 2026-12-09 — Cloud pivot". No checked box above was
rewritten by this amendment.
