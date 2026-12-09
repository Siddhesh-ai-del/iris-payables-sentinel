# agentcard/ — TASK-14 source for AgentCard_IRIS.pdf

Builds the final 1-page `AgentCard_IRIS.pdf` (repo root) from the official
Agent Card template (`3d73a6ff-ee36-4569-9540-05987e822e4c.pdf`, A4, fields 01-14).

## Rebuild

```bash
pip install reportlab   # only dependency
python3 agentcard/build_agentcard.py
pdfinfo AgentCard_IRIS.pdf | grep -E "^Pages: *1"
pdftotext AgentCard_IRIS.pdf - | grep -q "0.188.0"
pdftotext AgentCard_IRIS.pdf - | grep -qi "synthetic"
```

Optional explicit output: `python3 agentcard/build_agentcard.py <path.pdf>`.

## Files

- `build_agentcard.py` — generator; all card text lives in its `FIELDS` dict.
- `consistency-checklist.md` — field-by-field cross-check vs
  `deck/CodeRelay5_IRIS_skeleton.pptx` (deck is read-only input here).

## Truthfulness notes (do not weaken without re-verifying the demo)

- Field 05: OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free` primary
  (8/8 Reconciler, twice); Ollama `qwen2.5:7b` local fallback.
- Field 07: exactly 4 claimed capabilities; Memory (Zep) + Sandbox (Daytona)
  are NOT claimed (stretch).
- Field 10: no long-term memory carried between runs.
- Field 08: DENY blocked release (invoice unchanged, verified on cloud);
  ALLOW released on the local-fallback agent; cloud ALLOW run pending quota
  (TASK-07 attempt 2 pause was denied by a probe bug; attempt 3 hit the
  OpenRouter daily 429 before the release step).
- Field 12 #1: ERP-timeout injection verified live (TASK-07 attempt 2:
  retries, goods-receipt fallback, flagged in report; run 197.6s, 8/8).
- Header COLLEGE is `[TBD]` (same placeholder as the deck) — fill before submitting.
