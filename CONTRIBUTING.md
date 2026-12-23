# Contributing to IRIS Payables Sentinel

Thanks for taking the time to help. This project is a hackathon prototype, so
small, focused contributions are the easiest to review.

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Ground rules

- **Synthetic data only.** Never add real invoices, vendor names, email
  addresses, bank details or any personal data. Fixtures are invented.
- **No secrets.** API keys come from environment variables. Never commit a
  key, token, `.env` file or credential.
- **Disclose what you did not write.** If a change introduces a third-party
  component, model or dataset, update [ATTRIBUTION.md](ATTRIBUTION.md).
- **No surprises.** Keep the mock server zero-dependency (Node standard
  library only) unless there is a strong, documented reason.

## Reporting a bug

1. Search existing issues first.
2. Open an issue with the bug report form.
3. Include the exact commands, OS, Node.js version, TrueForge version and
   model, plus expected versus actual behaviour.
4. Redact secrets and any personal information from logs.

For security problems, do **not** open a public issue. Use
[SECURITY.md](SECURITY.md).

## Suggesting a feature

Open an issue with the feature request form. Lead with the problem you are
trying to solve, not the implementation. Say which project principle the idea
advances (synthetic data only, approval before irreversible action, evidence
over assertion, reproducible local stack).

## Development

Prerequisites: Node.js 18 or newer. The mock server and the tests need no
`npm install`.

```bash
git clone https://github.com/Siddhesh-ai-del/iris-payables-sentinel.git
cd iris-payables-sentinel
node mock-mcp/server.js          # terminal 1, listens on :8791
node mock-mcp/probe.js           # all mounts and tools respond
```

The full TrueForge stack is described in
[docs/local-run-notes.md](docs/local-run-notes.md).

### Tests

The suite is zero-dependency and runs directly with Node:

```bash
node tests/match.test.js
node tests/failure-injection.test.js
node tests/report.test.js
node tests/subagents.test.js
```

### TDD and coverage

- Write the failing test first, then the smallest change that makes it pass,
  then refactor.
- New logic should come with tests, and the project targets 80% coverage for
  changed code.
- Never delete or weaken a test just to make a change pass. If a test is
  wrong, fix it in its own commit with an explanation.

## Style

- CommonJS, Node standard library, no build step.
- Small modules with clear names. Prefer new objects over mutation.
- Handle errors explicitly; do not swallow them.
- Keep comments about *why*, not *what*.

## Commits

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>: <description>
```

Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `ci`.

## Pull requests

- Fill in the pull request template.
- Keep the change focused; link the issue it closes.
- Include tests and say how you ran them.
- Do not commit generated artifacts (test transcripts, render images,
  `__pycache__`, `.env` files).
- Confirm no secrets are staged: `git diff --cached | grep -iE 'api[_-]?key|secret|token'`.

Maintainers review on a best-effort basis. There is no SLA.
