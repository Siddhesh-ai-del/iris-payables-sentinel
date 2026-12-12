# Compliance checklist — IRIS poster (= official Agent Card template, filled)

Sources: ORIGINAL_TEMPLATE = `3d73a6ff-ee36-4569-9540-05987e822e4c.pdf`
(Code Relay 5.0 Agent Card, Web2 Agentic AI & Automation, Canva A4).
ORIGINAL_RULES = the template's own printed instructions (no separate rules
file exists; user confirmed 2026-12-12). Poster-builder prompt rules apply
only where they do not conflict with Priority 1 (template).

## Template requirements (Priority 1 — must hold)
- [ ] 1 page only, A4 portrait, template size/orientation unchanged
- [ ] Saved as `AgentCard_IRIS.pdf` (template footer instruction)
- [ ] Every field filled: TEAM NAME / COLLEGE / TEAM MEMBERS + fields 01–14
- [ ] Section names, numbers and order exactly as template (01–14, titles untouched)
- [ ] Header, footer, logos (truefoundry, trueforge, Code Relay), colours,
      box borders/positions unchanged — no design element moved/resized/recoloured
- [ ] Fonts: Poppins family only (template's font). Answers at 8pt = template
      subtitle size (template sets no answer size; nearest body style used)
- [ ] Answers only inside the template boxes, inside safe margins
- [ ] Field-specific template demands kept: 02 is one sentence; 05 names
      provider + reason; 06 names tools/data sources (≥2); 07 lists 4+
      patterns, each with where-used + why-it-fails-without, Human Approval
      compulsory; 08 lists each gated action + exact pause point; 09 says
      what each sub-agent hands back; 11 is actable in under 2 minutes
- [ ] Content agrees with the deck (`deck/CodeRelay5_IRIS_skeleton.pptx`)
      and with repo facts (fixtures, agent configs)
- [ ] Hint prompt lines replaced by answers (prompts are placeholders, not content)

## Poster-builder rules (apply where no conflict above)
- [ ] Plain language: problem/person first; jargon replaced or explained once
      in brackets; grandma test per section
- [ ] Hook number repeated plainly ("8 of 8"): field 05 + field 12
- [ ] No banned/AI words (poster list + no-ai-slop list); no emojis;
      0 em dashes (hyphens/commas only)
- [ ] Word target 200–300: see conflict note below; actual count reported
- [ ] Max 3 bullets/section — EXCEPT field 07 (template requires 4+ patterns)
- [ ] One concrete number/example per section
- [ ] /no-ai-slop run at: (1) after plain rewrite, (2) after each reviewer
      round, (3) final; each run logged in POSTER_PACK.md
- [ ] Exports: final PDF (template-native A4) + full PNG at 300 DPI
      (2480×3508) + 600px-wide thumbnail + blank template PNG
- [ ] Review loop: fresh-context sub-agent per round (poster + thumbnail +
      blank template + rules + reviewer prompt ONLY), max 3 rounds

## Known conflicts — resolved by Priority 1 (template wins)
1. Word target 200–300 vs mandatory 14 fields with mandated detail
   (model ID, tool names, 4 patterns with failure reasons, 3 failure modes).
   Resolution: fill every field completely; report actual word count.
2. "Max 3 bullets" vs field 07's "4 or more" patterns. Resolution: 4 items.
3. "One big number in the largest body size" vs fixed template sizes.
   Resolution: uniform 8pt (template subtitle size); hook number "8 of 8"
   repeated in SemiBold lead-ins instead of enlarging.
4. "Cut model names/tool names" vs fields 05/06/08 template demands +
   "agrees with your deck". Resolution: keep exact names, explain the
   concept in plain words around them; deep detail stays inside the
   template's own technical fields (05, 06, 14).
5. Export format/size not yet confirmed by organisers (user: ask later).
   Resolution: PDF + 300 DPI PNG + thumbnail; format flagged OPEN below.

## Open items
- [ ] Organiser-required export format/size (PDF? PNG? A4 confirmed by template)
- [ ] Deck slide 9 college still `[TBD]` — card is filled; update deck to match
- [ ] Final user approval before submission

## Sign-off (filled after review loop)
- [ ] Reviewer verdict PASS (or 3 rounds exhausted — reported honestly)
- [ ] Scores: clarity ≥9, all ≥8, template fidelity 10 (or exceptions listed)
- [ ] Zero unexplained technical terms in final reviewer list (or listed)
