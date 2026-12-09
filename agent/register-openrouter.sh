#!/usr/bin/env bash
# Register the OpenRouter model provider in a running TrueForge (pinned 0.188.0).
#
# Provider: openrouter (custom, base_url https://openrouter.ai/api/v1)
# Models:
#   nemotron-3-ultra-free -> nvidia/nemotron-3-ultra-550b-a55b:free
#   gemma-4-31b-free      -> google/gemma-4-31b-it:free (secondary, registered)
#
# The API key is read from the OPENROUTER_API_KEY environment variable only.
# Never commit its value, never pass it on the command line, and this script
# never prints it. TrueForge redacts the key in its responses. Must be run
# BEFORE agent/create-agent.sh so the agent's cloud model exists.
# Idempotent: POST creates the provider; a 409 (already exists) or an
# already-registered provider is updated with PUT after merging models[]
# so any models already on the provider are preserved.
#
# Prereqs: TrueForge on :8790 started with openrouter.ai in
# OUTBOUND_URL_ALLOWED_HOSTS (e.g. ["localhost","openrouter.ai"]), python3.
set -euo pipefail

TF="${TRUEFORGE_URL:-http://localhost:8790}"

if [ -z "${OPENROUTER_API_KEY:-}" ]; then
  echo "ERROR: OPENROUTER_API_KEY is not set (or is empty)." >&2
  echo "Set it in this terminal first, e.g.: export OPENROUTER_API_KEY=... (value not committed)." >&2
  exit 1
fi

export OPENROUTER_API_KEY
TRUEFORGE_URL="$TF" python3 - <<'PY'
import json
import os
import sys
import urllib.error
import urllib.request

TF = os.environ.get("TRUEFORGE_URL", "http://localhost:8790").rstrip("/")
KEY = os.environ.get("OPENROUTER_API_KEY", "")
if not KEY:
    print("ERROR: OPENROUTER_API_KEY is not set (or is empty).", file=sys.stderr)
    sys.exit(1)

DESIRED_MODELS = [
    {
        "model_id": "nvidia/nemotron-3-ultra-550b-a55b:free",
        "name": "nemotron-3-ultra-free",
        "properties": {"context_length": 32768},
    },
    {
        "model_id": "google/gemma-4-31b-it:free",
        "name": "gemma-4-31b-free",
        "properties": {"context_length": 32768},
    },
]
BASE_URL = "https://openrouter.ai/api/v1"
PROVIDERS_PATH = "/api/v1/settings/model-providers"


def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        TF + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as resp:
            txt = resp.read().decode()
            return resp.status, json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        txt = e.read().decode()
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {"raw": txt[:2000]}


def guard_no_key_leak(blob):
    # Never print a leaking payload; just fail with a generic message.
    if KEY and KEY in blob:
        print("ERROR: server response unexpectedly contained the API key; refusing to print it.", file=sys.stderr)
        sys.exit(1)


def error_message(resp):
    msg = ""
    try:
        msg = resp.get("error", {}).get("message", "")
    except Exception:
        msg = ""
    if not msg:
        msg = "no error message returned"
    # The key must never appear in output, even inside a server error string.
    if KEY:
        msg = msg.replace(KEY, "***REDACTED***")
    return msg


def find_openrouter(providers_resp):
    for p in providers_resp.get("data", []):
        if p.get("name") == "openrouter":
            return p
    return None


def merged_models(existing_manifest):
    existing = []
    if existing_manifest:
        existing = existing_manifest.get("models") or []
    desired_names = {m["name"] for m in DESIRED_MODELS}
    kept = [m for m in existing if m.get("name") not in desired_names]
    return kept + DESIRED_MODELS


status, providers = req("GET", PROVIDERS_PATH)
guard_no_key_leak(json.dumps(providers))
if status != 200:
    print(f"ERROR: GET {PROVIDERS_PATH} -> HTTP {status}: {error_message(providers)}", file=sys.stderr)
    sys.exit(1)
print(f"GET {PROVIDERS_PATH} -> HTTP {status} providers={[p.get('name') for p in providers.get('data', [])]}")

existing = find_openrouter(providers)
if existing is None:
    manifest = {
        "type": "custom",
        "name": "openrouter",
        "base_url": BASE_URL,
        "auth": {"api_key": KEY},
        "models": DESIRED_MODELS,
    }
    status, resp = req("POST", PROVIDERS_PATH, {"manifest": manifest})
    guard_no_key_leak(json.dumps(resp))
    print(f"POST {PROVIDERS_PATH} -> HTTP {status}")
    if status == 409:
        print("Provider 'openrouter' already exists (409); falling through to PUT merge.")
        status2, providers2 = req("GET", PROVIDERS_PATH)
        guard_no_key_leak(json.dumps(providers2))
        if status2 != 200:
            print(f"ERROR: GET {PROVIDERS_PATH} -> HTTP {status2}: {error_message(providers2)}", file=sys.stderr)
            sys.exit(1)
        existing = find_openrouter(providers2)
    elif status not in (200, 201):
        print(f"ERROR: POST openrouter provider failed: {error_message(resp)}", file=sys.stderr)
        sys.exit(1)

if existing is not None:
    existing_manifest = existing.get("manifest") or {}
    # Preserve existing models (merged) and base_url; set/rotate the key from env.
    manifest = {
        "type": "custom",
        "name": "openrouter",
        "base_url": existing_manifest.get("base_url") or BASE_URL,
        "auth": {"api_key": KEY},
        "models": merged_models(existing_manifest),
    }
    status, resp = req("PUT", PROVIDERS_PATH, {"manifest": manifest})
    guard_no_key_leak(json.dumps(resp))
    print(f"PUT {PROVIDERS_PATH} (merge models, preserving existing) -> HTTP {status}")
    if status != 200:
        print(f"ERROR: PUT openrouter provider failed: {error_message(resp)}", file=sys.stderr)
        sys.exit(1)

status, models_resp = req("GET", "/api/v1/models")
guard_no_key_leak(json.dumps(models_resp))
if status != 200:
    print(f"ERROR: GET /api/v1/models -> HTTP {status}: {error_message(models_resp)}", file=sys.stderr)
    sys.exit(1)
names = [m.get("name") for m in models_resp.get("data", [])]
print(f"GET /api/v1/models -> HTTP {status} models={names}")
if "openrouter/nemotron-3-ultra-free" not in names:
    print("ERROR: openrouter/nemotron-3-ultra-free not listed after registration.", file=sys.stderr)
    sys.exit(1)
print("OK: provider openrouter registered; openrouter/nemotron-3-ultra-free listed.")
PY
