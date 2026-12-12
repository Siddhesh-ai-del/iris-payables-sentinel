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
| `agent/iris-payables-sentinel.json` | Agent spec: fixed model `openrouter/nemotron-3-ultra-free` (cloud primary; server-side local fallback agent `iris-payables-sentinel-local-fallback` uses `ollama-local/qwen25-7b`), combined `iris-mock` MCP server with preloaded dotted tool names, and literal-name approval gates for payment release and message sending. |
| `agent/register-openrouter.sh` | Registers the `openrouter` TrueForge model provider from the `OPENROUTER_API_KEY` environment variable (value never committed or printed); run before `create-agent.sh`. |
| `agent/create-agent.sh` | Registers the combined mock MCP server in TrueForge and creates (or updates) the `iris-payables-sentinel` agent from the spec above. |
| `docs/local-run-notes.md` | Exact local commands and evidence recorded while bringing the stack up. |
| `deck/` | Skeleton pitch deck and the script that builds it. |
| `scripts/reset-fixtures.sh` | Restores tracked fixture files to their committed state. |
| `ATTRIBUTION.md` / `LICENSE` | Third-party attribution, pre-existing-project disclosure, and this repository's licence. |

### Pre-existing projects and disclosure

Team IRIS discloses the following pre-existing components, used but not authored by the team. TrueForge is the pre-existing open-source agent harness by TrueFoundry, used here as the agent runtime, pinned to version 0.188.0 and distributed under the MIT licence (see `ATTRIBUTION.md` and `LICENSE` in this repository). The cloud primary model (`nvidia/nemotron-3-ultra-550b-a55b:free` via the OpenRouter provider `openrouter/nemotron-3-ultra-free`) and, for the local fallback, Ollama and the `qwen2.5:7b` model are likewise pre-existing runtime/model components; see `.hackathon/decisions/model-decision.md` (including its 2026-12-09 cloud-pivot amendment) for the selection evidence. Those models' licence terms are `[UNVERIFIED]` in this repository because no model licence file is present here. Competition PDFs/PPTX files present in a local checkout root are event materials, were untracked when this section was written, and are not claimed as team-authored project code.

Built by Team IRIS in this repository are the mock MCP server, the synthetic fixtures and expected-exception ground truth, the agent spec and its registration scripts, the workflow instructions in that spec, the local run notes, the deck skeleton and build script, the fixture-reset script, and these project documents. Mock state is in-memory only and resets when the mock server restarts. The cloud primary path needs an OpenRouter credential, which must be supplied through the `OPENROUTER_API_KEY` environment variable only, is stored only in the TrueForge server-side provider config, and is never committed; the optional local fallback path needs no API key because Ollama is used keyless and the mock MCP runs on localhost without credentials.

## Round 2 roadmap

If we reach Round 2 (30 hours on-site), wrapping the embeddable UI (`@truefoundry/trueforge-ui`) around our agent is the obvious upgrade — that would make the demo look like our product instead of TrueForge's. Round 1 intentionally uses TrueForge's bundled chat UI (declared in the deck and Agent Card): the judged work is the agent design, approval gates, and mock systems, all of which are ours.

## Quick start

Prerequisites assumed, not installed by these steps: Node.js available for the mock server and for running TrueForge via `npx` (the mock package requires Node 18 or newer; `[UNVERIFIED]` what minimum TrueForge itself requires, so follow its own quick-start if your Node is older), plus `git`, `curl`, and `python3` for the registration scripts, plus an OpenRouter API key supplied through the environment (step 2). Ollama is not required for the cloud primary path in these steps; it is only for the optional local fallback described after the steps. On the free cloud tier, allow at least 420s for a single-turn full sweep, with a smoke check and one retry before falling back locally (see `.hackathon/decisions/model-decision.md`, cloud-pivot amendment).

Environment notes: the registration script `agent/register-openrouter.sh` reads `OPENROUTER_API_KEY` from the environment only and never prints it, and `agent/create-agent.sh` honours `TRUEFORGE_URL` (default `http://localhost:8790`) and `MOCK_MCP_URL` (default `http://localhost:8791/mcp`). TrueForge must be started with `openrouter.ai` in `OUTBOUND_URL_ALLOWED_HOSTS` (step 2, applied at step 3) or its server-side outbound check can block registering the OpenRouter provider. No `OLLAMA_*` environment variable is read by this repository's scripts; Ollama notes for the fallback are after the steps. If you run a second TrueForge instance on the same machine while the first is up, both share the default standalone sqlite DB (`~/.local/share/trueforge/db/db.sqlite`); isolate the second instance by starting it with `XDG_DATA_HOME=/tmp/<some-dir>` (TASK-15 clean-clone drill finding; irrelevant on a fresh machine running a single instance).

1. Clone this repository and enter the cloned directory: `git clone [PUBLIC-REPO-URL] && cd <cloned-directory>` — substitute the eventual public repository URL, or a local filesystem path to an existing checkout; this local checkout has no git remote configured (`git remote -v` is empty), so no public URL is claimed here.
2. In the terminal that will run TrueForge, set the OpenRouter key (substitute your real key locally; never commit it) and the outbound allowlist: `export OPENROUTER_API_KEY=...` and `OUTBOUND_URL_ALLOWED_HOSTS='["localhost","openrouter.ai"]'`.
3. Start TrueForge, pinned, in that terminal and leave it running: `npx --yes @truefoundry/trueforge@0.188.0 --port 8790` — the environment from step 2 must be present in the same terminal (if you use a separate terminal for TrueForge, set the same `OUTBOUND_URL_ALLOWED_HOSTS` there); it serves `http://localhost:8790`.
4. Start the mock MCP server in another separate terminal and leave it running: `node mock-mcp/server.js` — it listens on port 8791 (combined mount `/mcp` with dotted tool names, plus per-server mounts) and needs no install step, per `mock-mcp/README.md`.
5. Open `http://localhost:8790` in your browser to confirm TrueForge is up — `[UNVERIFIED]` the exact in-app navigation labels were not driven through the UI in this task; the URL serving HTTP 200 and the agent existing via the API were verified locally, and agent registration happens in the next two steps.
6. Register the OpenRouter provider in TrueForge: `bash agent/register-openrouter.sh` — reads `OPENROUTER_API_KEY` from the environment in this terminal (set it as in step 2 if this is a different terminal), registers provider `openrouter` at `https://openrouter.ai/api/v1` with models `nemotron-3-ultra-free` and `gemma-4-31b-free`, is idempotent (an existing provider is PUT-updated with models merged), and never prints the key; it requires step 3 to be running.
7. Register the mock MCP server and the agent in TrueForge: `bash agent/create-agent.sh` — verified by reading the script: it registers the combined mount as MCP server `iris-mock` pointing at `http://localhost:8791/mcp`, then creates the agent `iris-payables-sentinel` from `agent/iris-payables-sentinel.json` (updating it with PUT by id if it already exists; the spec names `openrouter/nemotron-3-ultra-free`, with no model hardcoded in the script); it requires steps 3, 4, and 6 plus `curl` and `python3`.
8. Restore the synthetic fixtures to their committed state: `bash scripts/reset-fixtures.sh` — this restores tracked files under `fixtures/` via git; because the mock mutates in-memory state only, restart the mock server from step 4 if it has already served a sweep (the mock README states restart is the fixture reset and there is no reset endpoint).
9. Open the `iris-payables-sentinel` agent at `http://localhost:8790` and paste this trigger into the agent chat: `Sweep today's AP exceptions` — expect a plan, tool calls against the mock, and human Allow/Deny pauses before any payment release or message send, per the agent spec; on the free cloud tier allow at least 420s for the full sweep.

### Cloud primary notes

The checked-in agent spec names `openrouter/nemotron-3-ultra-free` (OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free`), and the key is held only in the TrueForge server-side provider config after registration, redacted in API responses. Prompts and tool results do leave this machine to OpenRouter and its upstream on the cloud path, which is acceptable only because all demo data here is synthetic; never point this agent at real AP data. The secondary registered model `gemma-4-31b-free` was registered but not exercised in the cloud test, so relying on it is `[UNVERIFIED]` until its own smoke run.

### Local fallback (optional)

Ollama is not required for the cloud primary path above. The local fallback is the server-side agent `iris-payables-sentinel-local-fallback`, a copy of the primary spec whose only changes are its name and the model `ollama-local/qwen25-7b`; the checked-in spec in this repository remains the cloud primary, so `agent/create-agent.sh` (which creates only the cloud agent) is not used for the fallback. To recreate the fallback on a fresh instance, have Ollama running with `ollama pull qwen2.5:7b` done, then run these exact API commands (verified via API in the TASK-15 clean-clone drill, 2026-12-09; the drill used ports 8795/8796/11434, below uses the default ports 8790/8791 — substitute yours if they differ):

```bash
curl -s -X POST http://localhost:8790/api/v1/settings/model-providers -H 'Content-Type: application/json' -d '{"manifest":{"type":"custom","name":"ollama-local","base_url":"http://localhost:11434/v1","models":[{"model_id":"qwen2.5:7b","name":"qwen25-7b","properties":{"context_length":32768}}]}}'   # keyless Ollama provider: omit auth entirely; expect HTTP 201 (409 if already registered)
curl -s http://localhost:8790/api/v1/models   # expect ollama-local/qwen25-7b listed
curl -s -X POST http://localhost:8790/api/v1/settings/mcp-servers -H 'Content-Type: application/json' -d '{"manifest":{"type":"remote","name":"iris-mock","url":"http://localhost:8791/mcp","description":"Combined mock MCP (ERP/inbox/sheet, synthetic AP fixtures, dotted tool names)"}}'   # same payload as agent/create-agent.sh; expect HTTP 201
python3 -c "import json; s=json.load(open('agent/iris-payables-sentinel.json')); s['name']='iris-payables-sentinel-local-fallback'; s['manifest']['model']={'type':'fixed','name':'ollama-local/qwen25-7b'}; json.dump(s, open('/tmp/iris-local-fallback-spec.json','w'), indent=2)"
curl -s -X POST http://localhost:8790/api/v1/agents -H 'Content-Type: application/json' -d @/tmp/iris-local-fallback-spec.json   # expect HTTP 201
```

Then open the fallback agent instead of the primary; that path needs no API key. Escalation order is cloud free primary, then the local fallback, then cloud paid, per the decision amendment.

