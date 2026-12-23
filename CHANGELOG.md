# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

No release has been tagged yet, so every entry below is unreleased.

## [Unreleased]

### Added

- Zero-dependency mock MCP-over-HTTP server (`mock-mcp/`) for ERP, AP inbox and
  goods-receipt sheet, with a combined mount and per-server mounts.
- Synthetic AP fixtures and expected-exception ground truth (`fixtures/`).
- Agent specification and TrueForge registration scripts (`agent/`, `agents/`)
  with literal-name approval gates on payment release and outbound messages.
- Three-way match and exception classification (`reconciler/`).
- Report harness (`harness/`) and captured run reports (`reports/`).
- Zero-dependency Node test suite covering matching, failure injection,
  reporting and recorded sub-agent output (`tests/`).
- Round 1 deliverables: pitch deck, Agent Card, poster sources and the demo
  video package (`deck/`, `agentcard/`, `poster/`, `submission/`).
- Community health files: contributing guide, code of conduct, security
  policy, support guide, changelog, issue forms and pull request template.

### Changed

- README restructured around the product: overview, motivation, capabilities,
  status, installation, architecture and repository layout.
- Repository documentation and ownership metadata consolidated under
  `.github/` and `docs/`.

### Removed

- Tracked Python bytecode, deck render images, probe transcripts, a duplicate
  demo video and unused competition PDFs.
- Generated caches and session artifacts from version control (now ignored).

### Security

- No credentials are tracked. `.env` files, keys and certificates remain
  ignored by git.
