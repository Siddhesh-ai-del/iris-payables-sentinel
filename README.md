All that you need to know about Code Relay 5.0

Overview

Five editions. Pass the baton, build the future.

WebnD, the Web and Design Society of IIT Bhubaneswar, is back with the fifth edition of its flagship hackathon. Builders, dreamers and problem-solvers from across India will battle it out in two electrifying tracks: Web2 and Web3. 

PPI Opportunities

Top performers in the Web2 tracks get a shot at Pre-Placement Interview (PPI) opportunities from CSM Technologies. Build something great and it could land you more than a trophy.

Who Can Join the Relay

Open to everyone, whatever your discipline, degree or background
Squad up in teams of 2 to 4 members
Teammates can come from different colleges, schools or organisations
Teams lock the moment you register, with no swaps and no substitutions. Pick your dream team wisely.
Round 1: The Ideathon and Prototyping (Online)

Problem statements for both tracks drop for all registered teams.
Pitch your best idea in one PPT using the provided template by December 12.
Want to stand out? Attach a working prototype and score bonus points.
The most promising teams will be shortlisted and invited to the main arena.
Round 2: The Hackathon (On-site at IIT Bhubaneswar)

Shortlisted teams must report on campus by January 15. Miss the check-in and you are out of the race.
Get 30 hours of non-stop building, with power and internet on us throughout.
Take the stage and pitch live to the judges: your idea, your product and your business strategy.
Fair play matters. Pre-existing projects are allowed only if disclosed in advance, and undisclosed ones will be disqualified.
The Finale

Celebrate the final lap at a networking lunch with fellow participants, judges, sponsors and speakers. Great code gets you here, great connections take you further.

Mark Your Calendar

December 12: Round 1 PPT submission deadline
January 15: Reporting day for shortlisted teams at IIT Bhubaneswar
Why You Should Run This Relay

Tackle real-world problem statements across Web2 and Web3
Go from raw idea to working product in just 30 intense hours
Learn to sell your vision, not just your code
Meet the judges, sponsors and speakers who can shape your journey

Stages and Timelines
Nov
15
15 Nov 26, 11:59 PM IST
--> 12 Dec 26, 11:59 PM IST
Ideathon and Prototyping
Go to Unstop Home Page
Every great build starts with a great idea. Pitch yours for a spot in the on-site hackathon at IIT Bhubaneswar!

Tracks
Web2: Agentic AI x TrueFoundry, AI for Bharat, Social
Web3: AIxWeb3 x Soulverse, Onchain

How It Works

Problem statements will be shared with registered teams.
Submit one idea as a PPT using the provided template by December 12.
Bonus: attach a working prototype for extra points.
Keep in Mind

One submission per team
Teams are locked after registration
Late entries will not be accepted
Shortlisted teams move to Round 2.

Think big, pitch smart and let the relay begin!


Live
Submit
Jan
15
15 Jan 27, 10:00 AM IST
--> 17 Jan 27, 11:59 PM IST
Offline Round at IIT Bhubaneswar
Teams that make the cut will advance to Round 2 — a thrilling 30-hour, on-site hackathon at IIT Bhubaneswar. Bring your boldest ideas, pitch with confidence, and get ready to turn innovation into reality. Let the relay begin

---

## Project: IRIS Payables Sentinel (Team IRIS — appended project sections)

The text above this separator is the original Code Relay 5.0 competition instructions and is preserved unchanged. Everything below it is Team IRIS project documentation appended for this repository.

IRIS Payables Sentinel is a synthetic Accounts Payable (AP) exception-sweep agent for the TrueForge track. It ingests a small batch of synthetic invoices, purchase orders, and goods receipts, performs a 3-way match, classifies every invoice (clean, quantity mismatch, price variance, missing goods receipt, or duplicate), drafts chase messages for the exceptions, and pauses for human approval before any irreversible action such as releasing a payment or sending a message. All data is synthetic: no real money, email, or external systems exist in this demo.

### Repository map

| Path | What it is |
|---|---|
| `mock-mcp/server.js` | Zero-dependency mock MCP-over-HTTP server (Node standard library only, no install step) listening on port 8791; see `mock-mcp/README.md` for endpoints and tool names. |
| `fixtures/` | Synthetic AP fixtures: invoices, purchase orders, a deliberately large historical ledger, invoice emails, an approver directory, chase threads, goods receipts, and `fixtures/expected/exceptions.json` ground truth. |
| `agent/iris-payables-sentinel.json` | Agent spec: fixed model `ollama-local/qwen25-7b`, combined `iris-mock` MCP server with preloaded dotted tool names, and literal-name approval gates for payment release and message sending. |
| `agent/create-agent.sh` | Registers the combined mock MCP server in TrueForge and creates (or updates) the `iris-payables-sentinel` agent from the spec above. |
| `docs/local-run-notes.md` | Exact local commands and evidence recorded while bringing the stack up. |
| `deck/` | Skeleton pitch deck and the script that builds it. |
| `scripts/reset-fixtures.sh` | Restores tracked fixture files to their committed state. |
| `ATTRIBUTION.md` / `LICENSE` | Third-party attribution, pre-existing-project disclosure, and this repository's licence. |

### Pre-existing projects and disclosure

Team IRIS discloses the following pre-existing components, used but not authored by the team. TrueForge is the pre-existing open-source agent harness by TrueFoundry, used here as the agent runtime, pinned to version 0.188.0 and distributed under the MIT licence (see `ATTRIBUTION.md` and `LICENSE` in this repository). Ollama and the `qwen2.5:7b` model are likewise pre-existing local runtime/model components selected in `.hackathon/decisions/model-decision.md`; the model's licence terms are `[UNVERIFIED]` in this repository because no model licence file is present here. Competition PDFs/PPTX files present in a local checkout root are event materials, were untracked when this section was written, and are not claimed as team-authored project code.

Built by Team IRIS in this repository are the mock MCP server, the synthetic fixtures and expected-exception ground truth, the agent spec and its registration script, the workflow instructions in that spec, the local run notes, the deck skeleton and build script, the fixture-reset script, and these project documents. Mock state is in-memory only and resets when the mock server restarts, and any future cloud-fallback credential must be supplied through an environment variable only and never committed; the local path described below needs no API keys because Ollama is used keyless and the mock MCP runs on localhost without credentials.

## Quick start

Prerequisites assumed, not installed by these steps: Ollama installed with its daemon running (install Ollama separately first), Node.js available for the mock server and for running TrueForge via `npx` (the mock package requires Node 18 or newer; `[UNVERIFIED]` what minimum TrueForge itself requires, so follow its own quick-start if your Node is older), plus `git`, `curl`, and `python3` for the registration script.

Ollama environment notes: no `OLLAMA_*` environment variable is read by this repository's scripts. Ollama is reached at its default local endpoint `http://localhost:11434/v1` (OpenAI-compatible base URL, keyless) exactly as set in the provider-registration step below; if you run Ollama elsewhere, change `base_url` in that step to match, because the agent spec expects the model to be registered as `ollama-local/qwen25-7b`. The registration script `agent/create-agent.sh` does honour `TRUEFORGE_URL` (default `http://localhost:8790`) and `MOCK_MCP_URL` (default `http://localhost:8791/mcp`).

1. Clone this repository and enter the cloned directory: `git clone [PUBLIC-REPO-URL] && cd <cloned-directory>` — `[PUBLIC-REPO-URL]` is an honest placeholder for the eventual public repository URL; this local checkout has no git remote configured (`git remote -v` is empty), so no public URL is claimed here.
2. Pull the chosen local model (Ollama daemon from the prerequisites must be running): `ollama pull qwen2.5:7b` — this exact model name matches `.hackathon/decisions/model-decision.md`, which selected `qwen2.5:7b` for local tool-calling via the TrueForge provider/model name `ollama-local/qwen25-7b`.
3. Start TrueForge, pinned, in a separate terminal and leave it running: `OUTBOUND_URL_ALLOWED_HOSTS='["localhost"]' npx --yes @truefoundry/trueforge@0.188.0 --port 8790` — this is the exact pinned command recorded in `docs/local-run-notes.md`; it serves `http://localhost:8790`.
4. Register Ollama as a keyless TrueForge model provider (substitute a different `base_url` here if Ollama is not on the default local endpoint): `curl -s -X POST http://localhost:8790/api/v1/settings/model-providers -H 'Content-Type: application/json' -d '{"manifest":{"type":"custom","name":"ollama-local","base_url":"http://localhost:11434/v1","models":[{"model_id":"qwen2.5:7b","name":"qwen25-7b","properties":{"context_length":32768}}]}}'` — a fresh instance returns success as recorded in `docs/local-run-notes.md`; if the provider is already registered, continue (the run notes record that re-registering returns 409), and the model should then be listed as `ollama-local/qwen25-7b`.
5. Start the mock MCP server in another separate terminal and leave it running: `node mock-mcp/server.js` — it listens on port 8791 (combined mount `/mcp` with dotted tool names, plus per-server mounts) and needs no install step, per `mock-mcp/README.md`.
6. Register the mock MCP server and the agent in TrueForge: `bash agent/create-agent.sh` — verified by reading the script: it registers the combined mount as MCP server `iris-mock` pointing at `http://localhost:8791/mcp`, then creates the agent `iris-payables-sentinel` from `agent/iris-payables-sentinel.json` (updating it with PUT if it already exists); it requires steps 3–5 above plus `curl` and `python3`, and its combined-mount registration matches the dotted tool names in the agent spec.
7. Restore the synthetic fixtures to their committed state: `bash scripts/reset-fixtures.sh` — this restores tracked files under `fixtures/` via git; because the mock mutates in-memory state only, restart the mock server from step 5 if it has already served a sweep (the mock README states restart is the fixture reset and there is no reset endpoint).
8. Open `http://localhost:8790` in your browser and open the `iris-payables-sentinel` agent — `[UNVERIFIED]` the exact in-app navigation labels were not driven through the UI in this task; the URL serving HTTP 200 and the agent existing via the API were verified locally.
9. Paste this trigger into the agent chat: `Sweep today's AP exceptions` — expect a plan, tool calls against the mock, and human Allow/Deny pauses before any payment release or message send, per the agent spec.

