# Demo Video Script — IRIS Payables Sentinel (Round 1, Prototype tier)

> Required: ≤3 min, one live approval, the final report. Every frame must match the running build (H3).
> Record after the quota-reset ALLOW run (see plan). Screen-record 1920×1080, chat UI http://localhost:8790, terminal beside it.

## Setup before recording (not filmed)
1. `fuser -k 8791/tcp` then `node mock-mcp/server.js &` (clean 8 pending)
2. TrueForge running pinned 0.188.0 (already on :8790)
3. Agent: `iris-payables-sentinel` (cloud primary) open, new session
4. Terminal visible with `tail -f` of mock log (optional, for the injection beat)
5. Quota check: one tiny smoke turn; if 429 → postpone (local fallback clip alternative below)

## Beats (≤3:00)
| # | Beat | Time | On screen |
|---|---|---|---|
| 1 | Cold open: one invoice vs PO vs GR mismatch side by side; "AP clerks chase this by hand" | 0:00–0:20 | Fixture email + PO + GR sheet |
| 2 | Trigger: type "Sweep today's AP exceptions" | 0:20–0:30 | Chat, run plan appears |
| 3 | Work: Reconciler digests ledger off-root; exception table builds | 0:30–1:05 | Tool calls, exceptions |
| 4 | Failure + recovery: `[INJECT] erp_timeout` in terminal → retry → goods-receipt fallback | 1:05–1:25 | Terminal + chat narration |
| 5 | **The live approval:** `erp.release_payment` pause card → click **Allow** | 1:25–2:00 | Pause card (tool + args), Allow/Deny |
| 6 | **Final report:** scroll the report, timed "<2 min to act" | 2:00–2:40 | reports/latest.md or in-chat report |
| 7 | Close: 4 capabilities one-liner + "synthetic data, no keys" | 2:40–3:00 | Title card |

## Contingencies (honest, labeled on screen if used)
- **Quota unavailable:** shoot beats 1–6 with the local-fallback agent (`iris-payables-sentinel-local-fallback`), caption "local fallback model" on the approval beat; do NOT present it as the cloud run.
- **Injection not firing in the run:** separate terminal clip of the injection test (real output) with caption.
- **Approval card timing:** pause recording, resume after Allow; do not fake frames.

## Post
- ffmpeg trim/concat; target 1080p, ≤3:00, voice-over or captions.
- Truthfulness pass before upload (TASK-17).
