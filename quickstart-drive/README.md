# Try the connector flow (no server)

**Legacy manual demo / Demo manual anterior:** prefer the [new portable kit](../kit/README.md) for canonical records.

[Español](README.es.md) · [Full protocol](../docs/SPEC.md) · [Verified pilot](../docs/EVIDENCE.md)

This is a manual, no-code demonstration of the shared-data pattern using your own eligible Dot and Claude Artifact. It is not a secure Store implementation. Allow time for connector authorization; five minutes is a target, not a measured guarantee. The original pilot used a local deterministic validator to generate publication IDs; the manual demo below deliberately uses a demo-only envelope, not production protocol records.

1. In your own Google Drive create a blank test spreadsheet. Copy the [setup prompt](setup.md) to a connected assistant, or create the five tabs yourself with the listed headers. Use a new unpredictable challenge. Keep access restricted to authorized identities. If connectors cannot write, stop and report the exact permission error. Do not widen sharing.
2. In your Dot, paste the [Dot prompt](dot.md), substituting the URL and challenge. Check that it has appended a pending candidate in Inbox. If the tool cannot write, stop and report the blocker; do not claim success.
3. Independently read the proposed exercises; approve only if appropriate and copy the JSON into Published according to the [manual review instructions](setup.md). Do not ask the proposing AI to approve its own work.
4. In Claude, create a separate diagnostic Artifact by pasting the [Artifact prompt](artifact.md), granting the Sheets connector if needed. Refresh and test one exercise. Verify an actual new Feedback row. Ask Dot to read the receipt and acknowledge it. Use the same fresh challenge, rather than accepting a hardcoded value.
5. Confirm Inbox/Published/Feedback independently. Change the challenge and refresh to test freshness. The demo is interactive, not scheduled. For deterministic validation and canonical hashes, use the [local demo](../README.md#quick-start) and [spec](../docs/SPEC.md) instead.

Never publish the test sheet URL, connector secrets or personal content. See the [original example](../examples/english-phrasal-pack.json) and use it if you need known-safe original exercises.

Other project: [synthetic Arandu](arandu.md).
