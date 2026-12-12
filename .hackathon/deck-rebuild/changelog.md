# Change Log — Judge Deck Rebuild (3 rounds)

Final deck: `deck/CodeRelay5_IRIS_skeleton.pptx` + `deck/CodeRelay5_IRIS.pdf` (7 pp, 364 KB), builder `deck/build_deck_judge.py`. Copied to `submission/CodeRelay5_IRIS.pdf`.
**Process outcome: REVISE after round 3 (cap). Pass conditions NOT met — no score ≥8 achieved. This is the best of 3 iterations, shipped honestly.**

## Round 1 (REVISE, scores 4–6)
Found: capability numbering off-brief; unnamed competitors; unnamed model; dense slide 5; unexplained jargon; no scale on problem.
Changed: renumbered to brief (01/02/04/05) + "Not used: 03/06" line; named DevRev/Sierra/ServiceNow/Glean/OpsAgent with limits; exact model ID; deleted duplicate stack table; STEP 0 + "7 steps after trigger"; legend; INV-1043 scale (USD 100, 6 of 8 held); glosses moved to bullets; slide-1 contrast; (OPTIONAL) + instruction line removed.

## Round 2 (REVISE, scores 5–7)
Found: hollow Capability 05; slide-5 density/duplication; no visual proof; number continuity (INV-1041 vs 1043, timeouts ≠ held set); slogan wording.
Changed: MCP servers named (iris-mock: erp/inbox/sheet @8791) + honest no-Skill clause with sandbox defined; subheads "04 Failure drill"/"05 Feasibility"; deduped cost/key lines; real gate screenshot strip on slide 3; continuity captions; timeout identity VERIFIED different set (timeouts on INV-1041..1046, held = 1042/43/44/46/47/48) — wording kept separate; baseline bullet vs clerk/chatbot; duplicate Deny/Allow bullet deleted; plain-word replacements throughout.

## Round 3 (REVISE, scores 4–6)
Found: timing perceived as contradiction (197.6s run vs <2min claim); competitor comparison still asserted (no ERP-native/AP-automation baseline, no URLs); screenshot illegible at slide size; Skill risk remains.
Changed (post-review surgical patch only): slide-3 report bullet now reads "1-page report: reading takes under 2 minutes (timed run: 197.6s with retries)" — separates reading time from run time. Everything else shipped as reviewed in v3 (no round 4 per cap).

## Standing weaknesses (accepted, disclosed)
- Table/box text 9.5–11pt (template priority over ≥18pt preference); slide-5 boxes dense by template necessity.
- No custom Skill shipped (declared; Capability 05 rests on MCP tools actually used).
- Competitor claims softened ("checked Dec 2026 product docs") without URLs — sourcing debt vs ERP-native match controls.
- Slide 6 cards sparse (template; no invented roles/contacts). Slide 7 organizer contacts kept per user ruling (instruction line removed).
- Gate screenshot strip small but present with caption.

## Judge Q&A (also in slide-5 speaker notes)
1. "Isn't this just a chatbot?" — No: it executes an 8-box workflow across 3 systems, drafts chases, and stops at a human gate before payment/email; the video shows the release only after Allow.
2. "What if the model fails or times out?" — ERP timeout: retry → delivery-sheet fallback → flagged in report (round 2: 197.6s, 8/8). Unclear case: hold + pass to human. Tool failure: stop that step only, report blocked; the gate backstops every send/payment.
3. "Why TrueForge's UI, not your own app?" — The track mandates TrueForge (chat UI is a declared legal interface). Round 1 proves the agent job; Round 2 wraps @truefoundry/trueforge-ui so the demo looks like our product.

## Round 4 — v4 STE redistribution (user-directed scrap-and-rebuild, 7 slides kept)
Fresh builder `deck/build_deck_v4.py`: STE-flavored paragraphs (≤20-word sentences, active voice, terms defined in own sentences), content redistributed (invoice-bar visual slide 2, enlarged gate screenshot slide 3, slide-5 density halved), one hero example thread (INV-1043 held / INV-1041 released-at-gate labelled).
Reviewer (fresh): REVISE, scores 6/6/5/6/5/4/6 — better than v3 on Clarity/Story/Proof/Readability, equal elsewhere. SHIPPED v4 (best of 4).
Post-review micro-patch (unreviewed, wording only): removed 2 of 4 "never ungated" mantra instances (slide-4 baseline bullet, slide-5 drill cell); report bullet separates reading time from 197.6s run time.
Standing weaknesses unchanged: slide-5 density (template), no custom Skill (declared), competitor sourcing debt, slide-6 sparseness (no invented details).
