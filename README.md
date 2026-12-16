# Dot Artifact Bridge

[![Español](https://img.shields.io/badge/Language-Espa%C3%B1ol-blue)](README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Contribute](https://img.shields.io/badge/Contribute-Pull%20requests-purple)](CONTRIBUTING.md)
[![Feedback](https://img.shields.io/badge/Community-Feedback-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Website](https://img.shields.io/badge/Author-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

A Dot prepares English exercises. You practice in a Claude Artifact and choose whether to send your results back for the next lesson. The Bridge stores proposals and keeps human review separate from publication.

**[Start here · Choose your app](docs/START.md)**

[Claude Desktop · experimental local extension](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/dot-artifact-bridge.mcpb) · [Claude Code and Codex · plugin + Skill + MCP](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip)

These packages work with local examples. Hosted Dots and Artifacts require separate connections and consent.

![Animated diagram of the exchange](assets/bridge-flow-en.gif)

## English Journey in practice

The first session scored **2 out of 10**. After a reviewer approved the summary, the Dot wrote eight new sentences for the missed verbs and added two new verbs. The Artifact imported the follow-up lesson.

| Workflow | Available evidence |
|---|---|
| [Adaptive exercises](docs/EVIDENCE.md) | Live personal pilot. [How it worked](docs/GUIDE.md). |
| [Dot → Bridge → Artifact → Dot](docs/CROSS-VENDOR-PILOT.md) | Private MCP exchange with synthetic data and two approvals. |
| [Automatic Dot notification](assets/evidence/dot-mcp-event-live-2026-12-11.webp) | An operator emitted a test event. The Dot notified the user without polling. |
| [Approval → event → Dot](docs/PUBLICATION-PILOT.md) | The operator reported a private synthetic run. Approving the summary triggered one event. The Dot reported the matching event ID, record ID and sequence 2 without another prompt. |
| [Team deployment](docs/CONNECTED.md) | PostgreSQL alpha. Tests simulate external identity and webhook services. |

**Two different triggers.** The screenshot shows the manual v0.6 test signal. In the [v0.7 run](docs/PUBLICATION-PILOT.md), local review triggered delivery automatically. Both publication decisions stayed with the operator.

## Quick start

**For Claude Code or Codex**, [download Bridge Local](https://github.com/cesarriat/dot-artifact-bridge/raw/refs/heads/main/downloads/bridge-local.zip), extract the entire ZIP and open `setup-windows.cmd` on Windows. Choose Codex CLI, Claude Code or prepare only. You need Python 3.12+, access to Python packages and the selected client. Alternatively, ask your local assistant to do this.

> Inspect https://github.com/cesarriat/dot-artifact-bridge and docs/INSTALL.md. Keep any working connection. If a fresh installation is needed, install Bridge Local for this client. Verify read access without opening tunnels or approving records.

Setup prepares a synthetic database, a local MCP server and a plugin with the Skill. **Already running a server?** Use only the Skill or guidance plugin. [Installation guide](docs/INSTALL.md).

**Claude Code from the extracted directory**

```sh
python -I scripts/setup_bridge.py --client claude
```

Installs `bridge-local@cesarriat-local` with one local MCP server. The GitHub catalog offers `bridge-onboarding` for guidance only. [Steps and permissions](deploy/setup-plan.json).

**Verified scope.** Codex CLI on Linux discovered five local tools. Claude Code 2.1.346 installation was reported on Linux with one Skill and one MCP server. An authenticated Claude session and Windows installation remain unverified. A cloud Dot and Artifact each require a separately authorized connection. [Private pilot](docs/PUBLICATION-PILOT.md).

**Organizations.** Use an organization-controlled service with identity, project permissions and audit logs. The [enterprise architecture](docs/CONNECTED.md) is under evaluation. Keep real data out of the pilot.

[Live notification screenshot](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Technical guide and tests](docs/GUIDE.md) · [Roadmap](docs/DISTRIBUTION.md)

## The problem

A learner finishes a lesson in Claude. How can a Dot use those exact mistakes in the next lesson without asking the learner to copy a conversation? The Bridge stores an approved summary, links it to the original exercise and lets an authorized client retrieve it by ID.

**What about Claude Duet?** Duet draws on the same usage pool as the rest of Claude. If your work fits there, a single provider can be simpler. If a Dot already researches material and an Artifact teaches it, the Bridge lets you divide the work and share reviewed results. Each provider retains its own limits. [Claude plans and usage](https://claude.com/pricing).

## Why combine Dot + Bridge + Artifact?

| Option | Illustrative personal USD/month | Best fit |
|---|---:|---|
| Dot with Plus | 20 | Research, monitoring and notifications. |
| Artifact with Claude Pro | 20 | Interactive practice and explanations. |
| Duet + Artifact with Pro | 20 total | A Claude-only workflow with a shared allowance. |
| **Dot + Bridge + Artifact** | **40 + operations** | Reuse another agent’s work, keep the application and control what gets published. |
| Higher capacity plan | 100 scenario | Relieve a usage bottleneck at one provider. |
| API and custom automation | Usage-based | Control execution, measure work and process volume. |
| Script + Artifact | 20 + operations | Predictable updates from stable sources. |

If you already subscribe to both plans, incremental subscription spending may be zero. Adding Plus to Pro costs another USD 20 in this example. Compared with USD 100 the nominal gap is USD 60 before tax, infrastructure, maintenance and review. Capabilities differ.

**USD 20 is a subscription price.** It does not represent API credit or reveal internal cost per token. A subsidy cannot be inferred from that price. Compare cost per approved task and the share of tasks completed within quota. [Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) · [Pro and Duet](https://claude.com/pricing) · [Cost model](docs/ARCHITECTURE.md#economic-rationale).

## Multi-project architecture: one bridge, many applications

In the multi-project design, REST moves batches and MCP handles targeted requests. Models handle exceptions that need judgment. Each project has its own data and permissions. The four applications illustrate the design.

```mermaid
flowchart TD
    S["Official sources, RSS, APIs"] --> W["Scheduled collectors"]
    W -->|REST batches| B["Shared Bridge"]
    D["Dot / reasoning agent"] <-->|MCP or authorized adapter| B
    B --> R["Independent review"]
    R -->|Approved deltas| I["Project-specific consumers"]
    I --> A["Legal Artifact"]
    I --> M["Outfit IA"]
    I --> E["English tutor"]
    I --> Q["Sales queries (potential)"]
    I -->|Feedback| B
```

| Component | Function |
|---|---|
| **Skill** | Teaches AI how to use the Bridge and follow its rules. |
| **MCP** | Enables information retrieval, data submission and tool execution. |
| **REST** | Processes bulk data without requiring an LLM for every operation. |
| **Bridge** | Stores data, validates, coordinates and controls permissions. |
| **Plugin / extension** | Packages capabilities for easy installation by users. |
| **MCP Events** | Wakes the Dot when approved feedback is published. [Private pilot report](docs/PUBLICATION-PILOT.md). |

## Use cases — existing applications and potential integrations

### 1. Arandu Legal · synthetic pilot

When a Paraguayan agency moves a legal document, the Dot can propose a new source. A reviewer checks the document, date and legal status before the Artifact uses it in a cited explanation. The pilot used a fictional document. A news story is only a lead.

### 2. Outfit IA · proposed integration

The [wardrobe assistant](https://github.com/All-Aideas/outfit) identifies a missing garment. With permission it shares the category, budget and market. The Dot proposes offers with price, currency, timestamp and link. The user chooses which options to preview in the Artifact without uploading wardrobe photos or buying anything automatically.

### 3. English Journey · live pilot

The learner gets *iron out* and *phase out* right. The eight missed verbs return in new sentences alongside *flag up* and *step in*. The approved summary travels without personal answers. Further lessons should use original exercises and material with verified reuse rights.

### 4. Undocumented sales system · proposed integration

“What were net sales by branch last month after returns?” The Dot proposes a dictionary from authorized schemas and examples. A reviewer confirms the definition of net sales. The Artifact drafts a parameterized SQL query for review. Execution would require read-only access and row limits.

## When to use it — and when not to

| Situation | Reasonable choice |
|---|---|
| Frequently changing data, heterogeneous sources, exceptions, multiple apps reusing evidence | Bridge + agent + consumer with incremental refresh and review |
| One-off task, PDF summary, simple question or occasional lookup | Chat/Dot/Artifact alone. A bridge adds friction |
| Stable documented API and predictable transformation | Script/API + app. No agent needed |
| Static tutorial or utility | Artifact or conventional app alone |
| Very low volume and inexpensive API, or a single provider covers the workflow | One plan or direct API may cost less |
| Mission-critical service, high concurrency, strict real time or contractual SLA | Authorized APIs and a proper backend. Do not rely on personal quotas |
| Sensitive data, unverifiable permissions or prohibited transfer | Do not integrate until governance is resolved. Consider local processing |
| Unauthorized sources, unverifiable evidence or substantial legal uncertainty | Do not automate publication. Specialized review or discard |
| No capacity to maintain data contracts, review or authentication | Simplify. Two connected models do not solve governance |

## Documentation and community

- [Install the Skill or plugin](docs/INSTALL.md) · [Technical guide, tests and detailed examples](docs/GUIDE.md)
- [Architecture](docs/ARCHITECTURE.md) · [Evidence](docs/EVIDENCE.md) · [Roadmap](docs/DISTRIBUTION.md) · [Engineering log](docs/ENGINEERING-LOG.md)
- [Suggest improvements](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribute](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
