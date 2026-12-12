# v0.6 — private event-delivery experiment

**Status: PASS — six offline tests and one real private OpenAI Dot subscription, signed webhook delivery and autonomous reaction (11 December 2026 ART / 12 December UTC).** The closed v0.5 two-way MCP pilot and v0.4 adaptive Sheets pilot stay intact. This deliberately isolated event experiment proves transport before wiring events to approved publications.

## What changes

Instead of asking an agent to poll, the service advertises `bridge.pilot.ready`. The subscriber registers a verified HTTPS callback. A local operator emits a synthetic challenge. An SQLite outbox retries signed webhook delivery with stable event identity. No model inference API, paid cloud, Google Sheets or Claude connector is required for this experiment.

```mermaid
flowchart LR
  D[Dot] -->|subscribe through private HTTP tunnel| M[MCP Events pilot]
  O[Local operator] -->|synthetic challenge| Q[SQLite outbox]
  M --> Q
  Q -->|signed webhook| R[OpenAI callback]
  R -->|observed: event-triggered reaction| D
```

## Install and test privately

1. In an existing isolated Python environment, check out this branch/commit and run `python -m pip install -e ".[test]"` and `python -m pytest tests/test_event_pilot.py -q`. Use a **new** owner-only directory, not the existing v0.5 database. On Windows restrict its ACL to the operator; the SQLite DB contains callback secrets. Never upload it or log secrets.
2. Launch `python -m dot_artifact_bridge.event_pilot --directory PATH_TO_NEW_PRIVATE_DIR serve` (loopback port 8766, endpoint `http://127.0.0.1:8766/mcp`). Keep the process up; it runs the local delivery worker. Use the official tunnel-client HTTP upstream support to forward to that endpoint, not its stdio adapter. Preserve the previous tunnel configuration; preferably use a separate private tunnel/plugin, scoped to your personal workspace. Do not expose this server over a public URL.
3. Refresh the plugin's tools/events. Verify the event appears and `server_info` reports `0.6-event-pilot`. Ask the Dot: "Subscribe to bridge.pilot.ready on my test plugin. When it arrives, notify me with the exact challenge and event ID, without changing any data." The server initially denies callbacks because its allowlist is empty. Verify the callback hostname is an authentic OpenAI-controlled destination from the actual plugin subscription; configure ONLY that exact hostname via `BRIDGE_EVENTS_CALLBACK_HOSTS` and restart the pilot, then request subscription again. Do not blindly allow an observed domain. If identity cannot be verified, stop. Never allow wildcards. The server validates DNS addresses, pins the connection IP, verifies TLS hostname and disallows redirects. After verification, check:
   ```sh
   python -m dot_artifact_bridge.event_pilot --directory PATH_TO_NEW_PRIVATE_DIR status
   ```
   Expect one active subscription. No subscription = no test event.
4. Generate a new unpredictable synthetic challenge **locally**, after subscription (do not send it to the Dot). For example, generate with `python -c "import secrets; print('BRIDGE-EVENT-'+secrets.token_hex(12))"`. Then:
   ```sh
   python -m dot_artifact_bridge.event_pilot --directory PATH_TO_NEW_PRIVATE_DIR emit --challenge BRIDGE-EVENT-REPLACE_WITH_RANDOM
   python -m dot_artifact_bridge.event_pilot --directory PATH_TO_NEW_PRIVATE_DIR status
   ```
   Expect an accepted delivery with the event ID. Do not prompt the Dot again; wait for its autonomous response. Record the event ID, exact challenge, timestamp, receipt and matching Dot reaction, not callback URLs, keys or private workspace/tunnel IDs.
5. Ask the Dot to stop monitoring; verify unsubscribe and zero active subscriptions. Stop isolated processes and delete only the synthetic event directory after retaining sanitized evidence; restore the old tunnel configuration if it was changed.

## Live evidence

| Check | Result |
|---|---|
| Plugin discovery after Refresh tools | `bridge.pilot.ready` visible |
| Subscription | 1 active, independently read via MCP before emission |
| Emission | 22:19:57 ART, one newly generated local synthetic challenge (owner report) |
| Callback | Accepted on attempt 1, 2xx per server logic; exact status not recorded |
| Dot reaction | Owner screenshot: unsolicited notification at 22:20 ART, no polling |
| Independent receipt | `server_info` returned 1 event, matching ID, `accepted=true`, `attempts=1` |
| Integrity | SHA-256 of the screenshot's exact UTF-8 challenge matches `event_id` |

Spent synthetic challenge: `BRIDGE-EVENT-3b249ca426894fa681607002`

Event ID: `evt_52ddcb74d5e4d5933cfd9a3eee271027b76229a6490f9b8a5444402448cc09d2`

![Original live Dot screenshot](../assets/evidence/dot-mcp-event-live-2026-12-11.webp)

Original WebP supplied by the maintainer (11 December 2026, Argentina), with the task panel and the matching challenge/event ID. No private endpoint, credential or personal record appears. File SHA-256: `bf9488ab28b5dbce5a52a18082ff0950cb525d6d88f19731cca7244686043f04`.

See the [engineering log](ENGINEERING-LOG.md) for provenance and limitations. Real unsubscribe/renewal and automated approved-publication emission have not yet been tested. This is not a production delivery-rate benchmark.

## Test gates

- Discovery, idempotent subscribe, signed challenge/response verification, expiry, unsubscribe, persistent retry with stable ID, invalid destination rejection, HTTP route and notification: tested offline.
- Official OpenAI plugin rescan, real subscription/callback verification, actual webhook 2xx, and autonomous Dot response: **passed in the private owner pilot**. Real unsubscribe/renewal: pending.
- HTTP event discovery and subscribe requests were forwarded by the private tunnel; the callback was sent separately outbound via HTTPS. The Dot reacted autonomously in this account; availability for other accounts remains unverified.
- If a transport, plan or permission error blocks the subscription, record the exact sanitized error and stop. Do not substitute a scheduled poll, another echo, or a simulated callback for real evidence.
- Local-only, single authenticated workspace at the tunnel perimeter, no per-user auth in this separate experiment. The local listener is not production-authenticated. Keep owner-only machine and scoped workspace, never route through a public tunnel. No remote emitter, no approval tool, no connection to prior databases.
- Bounded expiration (1 h), max 5 subscriptions/100 events and 5 attempts. At-least-once, not exactly-once. Refresh is reverified; in-flight sends can race with cancellation. No replay cursor. No batching. Stateless MCP 2025 HTTP experimental subset; no MCP 2.0 server/discover support. Not a production server.
- Next, ONLY after this evidence: emit minimal approved-publication metadata transactionally when a real new summary is approved. OAuth, tenant isolation, durable generalized outbox/queue, stable public HTTPS and directory submission remain separate product work.

Official references: [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels), [Public plugin submission](https://developers.openai.com/plugins/deploy/submission).
