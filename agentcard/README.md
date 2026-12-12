# agentcard/ — TASK-14 source for AgentCard_IRIS.pdf

Builds the final 1-page `AgentCard_IRIS.pdf` (repo root) **on top of** the
official Agent Card template (`3d73a6ff-ee36-4569-9540-05987e822e4c.pdf`,
A4, fields 01-14): the template page, branding, logos and boxes are kept
untouched; only its hint text is redacted (text layer) and Team IRIS's
answers are typeset into each box in Poppins ~8pt. The script asserts no
field overflows its box. (The earlier ReportLab lookalike was replaced —
it did not match the official format.)

## Rebuild

```bash
pip install pymupdf    # only dependency; Poppins fonts are vendored in fonts/
python3 agentcard/build_agentcard.py
pdfinfo AgentCard_IRIS.pdf | grep -E "^Pages: *1"
pdftotext AgentCard_IRIS.pdf - | grep -q "0.188.0"
pdftotext AgentCard_IRIS.pdf - | grep -qi "synthetic"
pdftotext AgentCard_IRIS.pdf - | grep -q "Sapkal"
pdftotext AgentCard_IRIS.pdf - | grep -q "Provider and reason" && echo "HINT STILL PRESENT" || true
```

Optional explicit template/output:
`python3 agentcard/build_agentcard.py <template.pdf> <output.pdf>`
(defaults: template in repo root, output `<repo-root>/AgentCard_IRIS.pdf`).
The template PDF must be present in the repo root (it is the `3d73a6ff-...pdf` file).

## Files

- `build_agentcard.py` — generator; all card text lives in its `FIELDS` dict.
- `fonts/` — vendored Poppins Regular + SemiBold (SIL OFL, see `fonts/OFL.txt`).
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
- Header COLLEGE is filled per user instruction (2026-12-12):
  `Late G. N. Sapkal College of Engineering, Nashik`. The deck still says
  `[TBD]` for college — update the deck to match before submitting.
- Header members carry no `(lead)` marker (per user instruction).
- Wording was trimmed to fit the official boxes; e.g. field 14 drops the
  old "No custom UI/SDK in Round 1" line and field 13 lists a subset of
  the fixture files. No facts were added; check the checklist for deltas.
