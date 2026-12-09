#!/usr/bin/env bash
# Start the mock MCP-over-HTTP server (zero dependencies; no npm install needed).
set -euo pipefail
cd "$(dirname "$0")"
exec node server.js
