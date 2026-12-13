# Dot Artifact Bridge

[![Español](https://img.shields.io/badge/Language-Espa%C3%B1ol-blue)](README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Contribute](https://img.shields.io/badge/Contribute-Pull%20requests-purple)](CONTRIBUTING.md)
[![Feedback](https://img.shields.io/badge/Community-Feedback-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Website](https://img.shields.io/badge/Author-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

A Dot prepares English exercises. You practice in a Claude Artifact and choose whether to send your results back for the next lesson. The Bridge stores proposals and keeps human review separate from publication.

![Animated diagram of the exchange](assets/bridge-flow-en.gif)

## English Journey in practice

The first session scored **2 out of 10**. After a reviewer approved the summary, the Dot wrote eight new sentences for the missed verbs and added two new verbs. The Artifact imported the follow-up lesson. This run used a private Google Sheet.

| Workflow | Available evidence |
|---|---|
| [Adaptive exercises](docs/EVIDENCE.md) | Personal live pilot using Sheets. |
| [Dot → Bridge → Artifact → Dot](docs/CROSS-VENDOR-PILOT.md) | Private MCP exchange with synthetic data and two approvals. |
| [Automatic Dot notification](assets/evidence/dot-mcp-event-live-2026-12-11.webp) | An operator emitted a test event. The Dot notified the user without polling. |
| [Approval → event → Dot](docs/PUBLICATION-PILOT.md) | Tested with a simulated receiver. A live approval-triggered Dot response is pending. |
| [Team deployment](docs/CONNECTED.md) | PostgreSQL alpha. Tests simulate external identity and webhook services. |

## Get started

**To try English Journey without running a server**, open the [Google Sheets kit](kit/README.md). Use a private spreadsheet with authorized Drive access in ChatGPT and Sheets access in Claude. The kit includes the data layout, Apps Script and instructions for both clients. Use fictional data and keep sharing restricted.

**For developers**, clone this repository and run the demo from its root in a Python 3.12 virtual environment. It uses a temporary database and simulated review.

```sh
python -m pip install -e ".[test]"
python examples/run_local_demo.py
```

Expect one publication with ten exercises and a successful duplicate check. [Local REST and MCP examples](docs/GUIDE.md#quick-start).

## How it connects

```mermaid
flowchart TD
  D["ChatGPT · Dot"] -->|Proposes| B["Bridge"]
  B --> R{"Human review"}
  R -->|Approved| P["Publication"]
  R -->|Rejected| X["Unpublished"]
  P --> A["Claude Artifact"]
  A -->|Pending feedback| B
  P -.->|Approved feedback event · under test| D
```

| Component | Function |
|---|---|
| **Skill** | Teaches AI how to use the Bridge and follow its rules. |
| **MCP** | Enables information retrieval, data submission and tool execution. |
| **REST** | Processes bulk data without requiring an LLM for every operation. |
| **Bridge** | Stores data, validates, coordinates and controls permissions. |
| **Plugin / extension** | Packages capabilities for easy installation by users. |
| **MCP Events** | Enables Dot workflows to react to compatible events (v0.6 private live pilot verified: signed webhook and autonomous Dot notification). |

## Scope and security

The [private connector](docs/PUBLICATION-PILOT.md) targets the v0.7 SQLite pilot for the next test. The generic demo server lacks authentication and must stay on localhost. The [onboarding Skill](distribution/skills/bridge-onboarding/SKILL.md) guides an authorized client. The Sheets kit ZIP serves a separate workflow. A public plugin is not yet available.

SHA-256 identifies content. Permissions and review determine who can publish. Keep credentials out of chats and Artifacts.

## Documentation and community

- [Arandu Legal, Outfit, English Journey, sales queries and cost comparisons](docs/GUIDE.md)
- [Architecture](docs/ARCHITECTURE.md) · [Contract](docs/SPEC.md) · [Evidence](docs/EVIDENCE.md)
- [Next test and distribution](docs/DISTRIBUTION.md) · [Engineering log](docs/ENGINEERING-LOG.md) · [Changes](CHANGELOG.md)
- [Report an issue](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribute](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
