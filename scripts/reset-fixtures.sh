#!/usr/bin/env bash
# Restore tracked synthetic fixtures to their committed state (TASK-11).
#
# The mock MCP server mutates in-memory state only and never writes fixture
# files to disk (see mock-mcp/README.md: "Restart = fixture reset. There is
# intentionally no reset endpoint and no write to disk."), so this script
# only needs to undo any local edits to tracked files under fixtures/.
# Note: if the mock MCP server is currently running and has already served
# a sweep, restart it (node mock-mcp/server.js) after running this script to
# clear its in-memory state; this script does not manage that process.
set -euo pipefail

cd "$(dirname "$0")/.."

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git checkout -- fixtures/
  # Fail loudly if anything under fixtures/ still differs from HEAD.
  git diff --exit-code -- fixtures/ >/dev/null
else
  echo "reset-fixtures: not inside a git work tree; skipping git checkout" >&2
fi

# Verify the expected fixture files are present and non-empty.
test -s fixtures/erp/invoices.json
test -s fixtures/erp/purchase_orders.json
test -s fixtures/erp/ledger.json
test -s fixtures/inbox/invoice_emails.json
test -s fixtures/expected/exceptions.json
test -s fixtures/gr/goods_receipts.csv

echo "Fixtures restored to committed state."
