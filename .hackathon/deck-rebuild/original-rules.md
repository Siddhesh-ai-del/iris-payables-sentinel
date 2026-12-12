# ORIGINAL RULES (extracted from track PDF + official template — reviewer input)

Source: `14e9ee7d-55a5-44fb-a335-11563409d61a.pdf` (Web2 Agentic AI & Automation, Code Relay 5.0),
template `Code Relay 5.0.pptx` (7 slides), event README.

## Hard requirements from the track brief
1. Agent completes a real job of **5+ steps across 2+ tools/data sources**; must plan, act,
   **recover from ≥1 failure**, **pause for human approval before any irreversible action**,
   end with a **report a human can act on in under 2 minutes**.
2. Built around **TrueForge MUST use at least 4 of 6 capabilities; Tool Approval is COMPULSORY**.
   For each used capability: state **where in the workflow it is used and why the agent fails without it**.
   Capabilities: 01 Tool Approval, 02 Sub-Agents, 03 Memory, 04 Context Engineering,
   05 MCP Tools & Skills, 06 Sandboxed Code Execution.
3. Declare: **models** (provider + why), **tools** (MCP servers + custom Skills), **interface**
   (TrueForge chat UI / TS SDK / embeddable UI / HTTP API).
4. Ground rules: free tiers/open-source only; **synthetic/anonymized data only**; never commit API keys.
5. NOT ACCEPTED: generic Q&A chatbots, "chat with your PDF", plain RAG, resume screeners, study buddies.

## Required pitch-deck content (official template, PDF ≤10 slides, ≤10 MB)
- 01 Agent workflow: step-by-step diagram, trigger → final report
- 02 Architecture: Model → Tools/Skills → TrueForge layers → interface
- 03 TrueForge capability map: 4+ capabilities, where each is used, why needed
- 04 Failure drill: 3 most likely failures + agent response in each case
- 05 Feasibility: what you'll build first, risks, costs

## Template structure (7 slides, order + names fixed — USER RULING: strictly these 7, no added pages)
1. YOUR IDEA (title, team, domain, track)
2. 01 PROBLEM STATEMENT
3. 02 PRODUCT IDEA
4. 03 HOW UNIQUE IS IT?
5. 04 TECH STACK
6. TEAM MEMBERS
7. REACH OUT TO US!! (template note: "You can remove this during submission" — team ruling: keep all 7 template pages)
