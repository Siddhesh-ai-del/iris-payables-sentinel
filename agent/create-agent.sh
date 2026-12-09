#!/usr/bin/env bash
# Register the combined mock MCP server and the iris-payables-sentinel agent
# in a running TrueForge (pinned 0.188.0). Idempotent: an existing agent is
# updated with PUT. No keys in this script (localhost mock MCP; the cloud
# model key lives only in the TrueForge server-side provider config).
#
# NOTE: provider `openrouter` must be registered first
# (`agent/register-openrouter.sh`, run it before this script) so that
# openrouter/nemotron-3-ultra-free exists. The model name is read from
# iris-payables-sentinel.json (SPEC below); no model is hardcoded here.
#
# Prereqs: TrueForge on :8790 with provider openrouter/nemotron-3-ultra-free
# registered, mock MCP on :8791, python3 for JSON reshaping. (The optional
# local fallback agent, iris-payables-sentinel-local-fallback, uses
# ollama-local/qwen25-7b instead; see README local fallback notes.)
set -euo pipefail

TF="${TRUEFORGE_URL:-http://localhost:8790}"
MOCK="${MOCK_MCP_URL:-http://localhost:8791/mcp}"
SPEC="$(cd "$(dirname "$0")" && pwd)/iris-payables-sentinel.json"

echo "== register MCP server 'iris-mock' -> $MOCK"
curl -s -X POST "$TF/api/v1/settings/mcp-servers" \
  -H 'Content-Type: application/json' \
  -d "{\"manifest\":{\"type\":\"remote\",\"name\":\"iris-mock\",\"url\":\"$MOCK\",\"description\":\"Combined mock MCP (ERP/inbox/sheet, synthetic AP fixtures, dotted tool names)\"}}" \
  -w '\nHTTP %{http_code}\n' || true

echo "== tools exposed by iris-mock (expect the 10 dotted names)"
curl -s "$TF/api/v1/mcp-servers/iris-mock/tools"
echo

echo "== create agent iris-payables-sentinel (existing -> PUT update)"
code=$(curl -s -o /tmp/iris-agent-create.json -w '%{http_code}' -X POST "$TF/api/v1/agents" \
  -H 'Content-Type: application/json' -d @"$SPEC")
echo "POST /api/v1/agents -> HTTP $code"
cat /tmp/iris-agent-create.json; echo
AGENT_ID=$(python3 -c "
import json,sys,urllib.request
try:
    d=json.load(open('/tmp/iris-agent-create.json'))
    sys.stdout.write(d.get('data',{}).get('id',''))
except Exception:
    pass
")
if [ "$code" != "201" ]; then
  # PUT /agents/{agent_id} takes the immutable id, not the name (openapi.json).
  AGENT_ID=$(curl -s "$TF/api/v1/agents?agent_name=iris-payables-sentinel" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for a in d.get('data',[]):
    if a.get('name')=='iris-payables-sentinel':
        print(a.get('id','')); break
")
  python3 - "$SPEC" > /tmp/iris-agent-update.json <<'PY'
import json, sys
spec = json.load(open(sys.argv[1]))
print(json.dumps({"description": spec["description"], "manifest": spec["manifest"]}))
PY
  code=$(curl -s -o /tmp/iris-agent-update-resp.json -w '%{http_code}' -X PUT "$TF/api/v1/agents/$AGENT_ID" \
    -H 'Content-Type: application/json' -d @/tmp/iris-agent-update.json)
  echo "PUT /api/v1/agents/$AGENT_ID -> HTTP $code"
  cat /tmp/iris-agent-update-resp.json; echo
  [ "$code" = "200" ]
fi

echo "== verify persisted agent (id $AGENT_ID)"
curl -s "$TF/api/v1/agents/$AGENT_ID"
echo
