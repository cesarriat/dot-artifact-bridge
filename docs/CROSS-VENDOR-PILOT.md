# Cross-vendor synthetic pilot (v0.5)

## Observed on 10–11 December 2026

The private OpenAI tunnel and diagnostic echo worked in ChatGPT. The owner
reported the same echo from the Dot. After replacing the stub with the
synthetic SQLite server, the ChatGPT plugin initially retained its old tool
metadata and returned JSON-RPC -32602. Refreshing the plugin fixed discovery.
A direct ChatGPT call then confirmed 0.5-pilot and an empty publication list.

The owner reported a successful Dot submission and independently inspected the
pending record in SQLite through a local agent. A separate ChatGPT read
correctly failed while pending. The owner approved it locally; the Dot reported
successful readback. Direct ChatGPT readback confirmed the matching synthetic
challenge, full record ID/hash, and publication sequence 1.

## Dec 11 — Claude chat checkpoint

The owner reported successful Claude chat calls through the authenticated HTTP
consumer adapter and a temporary outbound HTTPS tunnel to the same SQLite
store. Local checks reported 401 for no/wrong credential, 404 on the review
route, exactly four consumer tools, matching seq 1, record ID/hash and challenge,
and no writes. The OpenAI tunnel continued operating. An independent ChatGPT
MCP list call still showed the matching record as seq 1.
CI for the HTTP implementation succeeded ([run 48895570106](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48895570106)).

## Dec 11 — Actual private Artifact runtime checkpoint

The owner supplied a local Claude Code report comparing server state before and after opening the Artifact and clicking its feedback button. This is additional evidence, not a substitute for independent inspection of the owner's machine.

| Check | Reported result |
|---|---|
| HTTP request count | 11 → 17 (six new calls: server_info, list, read, submit feedback, pending-read attempt, list) |
| Other clients during test | Zero Claude chat calls; zero new OpenAI tunnel calls during the window |
| SQLite record | Synthetic session_summary, ID prefix 613faa84, exact expected hash from a separate copy |
| Payload | Fixed fictional feedback, pack ID matching publication 1, 0/1 correct, follow up missed |
| Review gate | Pending; no reviewer or publication sequence; one approved publication only |
| Integrity | integrity_check OK |

A direct ChatGPT MCP list call subsequently still showed only publication 1. The pending record itself remains inaccessible through that list by design. At that checkpoint the remaining step was explicit local human review and Dot readback. No event subscription or automatic trigger has been verified. The earlier Sheets pilot is preserved. See [engineering log](ENGINEERING-LOG.md) and [distribution roadmap](DISTRIBUTION.md).

## Dec 11 Argentina / Dec 12 UTC — Closed bidirectional MCP round trip

The owner reported that Claude Code verified local human approval of the synthetic feedback, publication 2, no change to publication 1, exactly two records/two publications, no pending records and SQLite integrity OK. The Dot reported list/get returning this same approved feedback. ChatGPT independently called both real MCP tools, list_demo_publications(after=1) and get_demo_record, and directly observed the following matching result:

```json
{
  "id": "613faa84acc2bf2f0ba9c1c390a4615a805ae1b6d9e846b525f982b5df681a59",
  "kind": "session_summary",
  "publication_seq": 2,
  "payload": {
    "correct": 0,
    "missed_verbs": [
      "follow up"
    ],
    "pack_id": "a676eb3d81c3893f6402a8538254c4bb6a33b683b503b2efe469d9727aa4d4b0",
    "total": 1
  },
  "content_hash": "613faa84acc2bf2f0ba9c1c390a4615a805ae1b6d9e846b525f982b5df681a59"
}
```

This closes the controlled synthetic Dot → Bridge → human approval → Claude Artifact → Bridge → human approval → Dot round trip. Artifact runtime/local approval evidence is owner-reported; independent MCP readback confirms the final publication. No Google Sheets participated. No automatic event or production deployment is claimed. Retain this checkpoint rather than repeating it; the next distinct test concerns event-triggered execution. Stop the temporary Claude HTTPS tunnel and revoke the test token when done.

## Consumer-only MCP over HTTPS

The OpenAI tunnel remains unchanged on the producer side. Claude Pro supports
remote custom MCP connections with a bearer API key. Its cloud backend cannot
reach localhost or the OpenAI private tunnel directly.

Run the isolated HTTP consumer adapter on the same authorized personal host
and existing synthetic-pilot directory as the stdio server. It deliberately
shares the SQLite database, not a fresh copy. It exposes four tools, never
approval, producer submission or arbitrary REST routes. Authentication is a
fresh high-entropy pilot token, not an OpenAI or Anthropic inference API key.
It is scoped to this short-lived synthetic demo and is NOT production OAuth.

1. From the v0.5 branch, install in an isolated Python 3.12+ venv. Run
   `python -m pytest tests/test_pilot_http.py -q`.
2. Generate a fresh token using the OS CSPRNG (`secrets.token_urlsafe(32)`).
   Supply it to the process through the local environment variable
   BRIDGE_CLAUDE_TOKEN. Do not include it in chat, source, shell arguments,
   URLs, screenshots or logs. Enter it in Claude's connector credential UI.
3. Launch
   `python -m dot_artifact_bridge.pilot_http --directory EXISTING_SYNTHETIC_DIR`
   on loopback port 8765. The module refuses a nonexistent pilot DB.
4. A temporary outbound HTTPS forwarding service can be used for a short test.
   For example, Cloudflare Quick Tunnel is free and temporary, but has no SSE
   support. The adapter uses stateless JSON responses, not SSE. Configure
   origin Host override to 127.0.0.1:8765 (verify the installed cloudflared
   help; e.g. `cloudflared tunnel --url http://127.0.0.1:8765 --http-host-header 127.0.0.1:8765`).
   Do not expose the older REST server or open inbound firewall ports. Use
   only a personal machine or one authorized for this test. Do not weaken
   authentication, DNS rebinding protection or TLS if forwarding fails.
5. Before connecting Claude, independently test the exact external HTTPS
   /mcp endpoint: no/wrong token returns 401, valid token initializes and
   lists exactly four tools, /v3/review returns 404, and an existing approved
   synthetic pack can be read with the same ID/sequence. If any check fails,
   stop the forwarding service. No personal, legal, workplace or real
   learning data should be available from this endpoint.
6. In Claude: Customize > Connectors > Add custom connector; enter the
   HTTPS URL ending in /mcp. Select API key, Send as Authorization: Bearer.
   Enter the token locally. Never paste it into a conversation or Artifact.
7. Test an ordinary Claude chat first, then create a private diagnostic
   Artifact using the connector capability in the Artifact runtime. Do not
   embed credentials, use arbitrary fetch, hardcode payloads, or treat a
   Claude chat or local Claude Code call as a live Artifact result.
8. The Artifact reads the approved pack, displays id, title, hash and seq,
   and on explicit user action calls submit_demo_feedback with pack_id.
   It sends fixed fictional feedback only. Operator verifies SQLite,
   reviews that record locally; the Dot reads the approved feedback.
9. Stop the external forwarding service and HTTP adapter at the end of the
   test, revoke/delete its temporary token and disconnect the test connector.
   The private OpenAI tunnel can remain running.

The external tunnel, Claude chat readback, and actual private Artifact runtime import and pending feedback have now been reported successful with server-side evidence. The synthetic return loop is now closed, with human approval and matching Dot/independent MCP readback. See the final checkpoint above.
If Claude cannot use the custom connector inside an Artifact,
record the boundary explicitly and retain the verified Sheets alternative.

## Local QA

The HTTP test directly exercised MCP JSON-RPC initialize, discovery and tool
calls. Missing/wrong credentials and an untrusted Host were rejected. Producer
and approval were unavailable. Pending data was inaccessible to the consumer.
Approved synthetic data could be read and deterministic feedback was
deduplicated and stayed pending. The two stdio tests also passed again.
Tests ran directly as Python functions in the development environment.

References:
- https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
- https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
- https://developers.openai.com/plugins/build/mcp-events
