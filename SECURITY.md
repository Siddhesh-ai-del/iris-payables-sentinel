# Security Policy

## Supported versions

This is a hackathon prototype with no tagged releases. Only the current state
of the `main` branch receives fixes, and there is no long-term support.

## Reporting a vulnerability

**Do not open a public issue for a security problem.**

Report it privately through GitHub Security Advisories:

https://github.com/Siddhesh-ai-del/iris-payables-sentinel/security/advisories/new

Include what you can: affected file or tool, reproduction steps, impact, and a
minimal proof of concept. Never include real credentials, personal data or
customer data. If a secret must be referenced, redact it.

You can expect an acknowledgement on a best-effort basis. This project has no
SLA and no bug bounty.

## Scope

In scope:

- Bypassing the approval gates on `erp.release_payment`, `inbox.send_email` or
  `inbox.send_chase`.
- Input-handling flaws in the mock MCP server or the registration scripts.
- A path that could leak an environment secret into the repository, logs or a
  model prompt.
- Any committed secret or credential.

Out of scope:

- Model answer quality, hallucination or prompt-injection behaviour that does
  not bypass a gate. All data in this demo is synthetic.
- Vulnerabilities in TrueForge, Ollama, OpenRouter or the underlying models.
  Report those to the upstream project.

## What this project guarantees

- All demo data is synthetic. There is no real money, email, ERP or customer
  data, and the mock tools have no real-world side effects.
- Mock state is in memory and resets when the server restarts.
- API keys are read from environment variables only and are never committed.
  The OpenRouter key is held in TrueForge's server-side provider configuration
  after registration.

Tool approval is a human-in-the-loop control for the demo, not a sandbox or a
security boundary. Do not point this project at real Accounts Payable data.
