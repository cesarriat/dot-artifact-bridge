# Changelog

## Unreleased

- Added a temporary budget demo, a decision QA matrix, optional diagnostics and an interactive Archify walkthrough. A missing decorative header image no longer blocks setup or review.

- Bridge Projects adds a project-scoped, read-only `get_record_status` receipt, exact totals, and bilingual local decision history. Rejections stay out of the published feed. No schema migration or change to the stable Windows installer.

- Bridge Local 0.2.0 installer, per-machine stdio MCP plugin, isolated runtime check and assisted setup instructions. The standalone onboarding downloads remain available for existing connections.

- Added opt-in `approve-notify` to the SQLite publication pilot. Guard the human review transaction against missing or multiple active subscriptions.
- Allow webhook cancellation without an explicit mode while keeping subscription validation strict. Read the local exercise fixture as UTF-8 on Windows.
- Lead with English Journey and move extended examples and cost comparisons into the [guide](docs/GUIDE.md).

## 0.9.0a1 — development

[Connected workspaces](docs/CONNECTED.md). Scoped MCP tools, optional PKCE review login, encrypted subscriptions, transactional PostgreSQL delivery queue and private Docker Compose configuration. No public deployment.

## 0.8.0a1 — development

[Private REST workspaces](docs/WORKSPACES.md), scoped JWT validation, PostgreSQL row policies, independent review panel, audit and transactionally queued summary events. Separate container and CI job. No hosted service or directory release.

## 0.7.0a1 — development

Private synthetic approval-triggered outbox, read-only event lookup and local review CLI. Explicit SQLite close and UTF-8 test reads, Windows launcher and cross-platform CI configuration. [Guide](docs/PUBLICATION-PILOT.md). 2026-12-16 · The operator reported a private synthetic run. Approving the summary triggered one event. The Dot reported the matching event ID, record ID and sequence 2 without another prompt.

## v0.6 — private experiment

Verified one real autonomous Dot notification from a manually emitted synthetic event. [Evidence](docs/EVENT-PILOT.md).

## v0.5 — private experiment

Bidirectional synthetic MCP exchange with human review and independent readback. [Log](docs/ENGINEERING-LOG.md).

## v0.4.0 — release candidate

Portable bootstrap and downloadable skill, private Sheets Apps Script review adapter, optional missed_verbs feedback and cross-language hash vectors. Single installable package; schema v0.3 and REST /v3 retained. Atomic candidate batches, pending reads and approved-record lookup, offline demo, CI, Docker (localhost only), no-code connector quickstart. Retains both long-form READMEs and animation assets. No remote endpoint, new vendor pilot, authenticated roles or background scheduling claimed.

## v0.3 — 2026-12-08

[Original tree and historical documentation](https://github.com/cesarriat/dot-artifact-bridge/tree/bb968831edd4b0e3fce43332fe08dd1e80ce40fc). Bidirectional English Journey Sheets pilot; local v0.3 store and REST/MCP, independent human review, synthetic Arandu. [Evidence](docs/EVIDENCE.md).

## v0.2.1 / v0.2

Legacy /v1 proof of concept and validation fixes; see [historical QA](https://github.com/cesarriat/dot-artifact-bridge/blob/bb968831edd4b0e3fce43332fe08dd1e80ce40fc/docs/QA-v0.2.1.md). The original benchmark (20 synthetic records, 8,000 evidence characters each) measured 5,059 vs 165,731 serialized bytes, not tokens or costs. [Benchmark result](docs/benchmark-result.json) and [historical reproduction script](https://github.com/cesarriat/dot-artifact-bridge/blob/bb968831edd4b0e3fce43332fe08dd1e80ce40fc/examples/benchmark_payload.py).
