# <img src="assets/Bridge-Cierre-Petroleo-9f866fb0.webp" width="96" height="96" alt="Bridge Projects"> Dot Artifact Bridge

[![Español](https://img.shields.io/badge/Language-Espa%C3%B1ol-blue)](README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Contribute](https://img.shields.io/badge/Contribute-Pull%20requests-purple)](CONTRIBUTING.md)
[![Feedback](https://img.shields.io/badge/Community-Feedback-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Website](https://img.shields.io/badge/Author-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

One AI proposes a change, you review it, and another application can use what you approve. In English Journey, a Dot prepared exercises and a Claude Artifact returned the learner’s mistakes to shape the next lesson.

## Step 1 · Copy this message into a new Claude chat

You can start before installing anything. Copy the entire block into Claude or use it in ChatGPT. [Guía y mensaje en español](README.es.md).

```text
I want to connect a ChatGPT Dot to a Claude Artifact.
Project repository: https://github.com/cesarriat/dot-artifact-bridge
Read https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md and check STATUS.md in the repo. Tell me if you cannot open them.

Explain with one example what they could do together. Ask what I want to achieve and what I already have. Let me answer in my own words, including “nothing yet”. If you can see my Artifacts, help me pick one. Otherwise ask only for a name or description. Never assume access.

Guide me one step at a time. Reuse existing work. Check available tools read-only before suggesting installation. If something fails, diagnose it, make only authorized fixes and retest just that step. Avoid duplicate records and repeated pilots. If I need another app, tell me where to go and give me a message to paste. Never ask for keys or approve on my behalf.
```

**Step 2 · Answer naturally.** For example, “I already have a budgeting Artifact. I want a Dot to find prices and let me decide which ones to use.” The next step depends on your answer.

### Local download if needed

**[Download Bridge Projects for Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/BridgeProjects-0.1.0-Windows.exe)** · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/SHA256SUMS.txt) · [Project guide](START-HERE.md) · [Status](STATUS.md)

The public 0.1.0 installer still shows the original purple icon. If Bridge Projects is already installed, open it and connect only the additional app.

Version 0.1.0 includes the Skill, a local MCP server and the **Review proposals** window. The download requires no GitHub account. The installer is unsigned. Automatic setup for a Dot and an Artifact on your own project is still in development.

![Animated diagram of the exchange](assets/bridge-flow-en.gif)

## Quick start

Optional local example. Skip it if you already have a project.

1. Install Bridge Projects. If already installed, open it and reuse your connection.
2. Choose a supported local client, select **Connect** and reopen the client.
3. Ask it to “Find my AI Events Radar project. If missing, create it with name, date and source fields. Propose one fictional test event and leave it pending.”
4. Approve or reject the entry in **Review proposals**. Ask the same client to list published records.

[Other platforms and projects](docs/PROJECTS.md) · [English demo](docs/START.md) · [Team architecture in alpha](docs/CONNECTED.md)

## English Journey in practice

The first session scored **2 out of 10**. After a reviewer approved the summary, the Dot wrote eight new sentences for the missed verbs and added two new verbs. The Artifact imported the follow-up lesson.

[Adaptive practice](docs/EVIDENCE.md) · [Manually triggered v0.6 notification](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Automatic v0.7 notification](docs/PUBLICATION-PILOT.md)

In the private v0.7 pilot with synthetic data, the operator reported that approving the summary triggered the Dot notification. The public installer covers the local workflow.

## Use cases — existing applications and potential integrations

### 1. Arandu Legal · synthetic pilot

When a Paraguayan agency moves a legal document, the Dot can propose a new source. A reviewer checks the document, date and legal status before the Artifact uses it in a cited explanation. The pilot used a fictional document. A news story is only a lead.

### 2. Outfit IA · proposed integration

The [wardrobe assistant](https://github.com/All-Aideas/outfit) identifies a missing garment. With permission it shares the category, budget and market. The Dot proposes offers with price, currency, timestamp and link. The user chooses which options to preview in the Artifact without uploading wardrobe photos or buying anything automatically.

### 3. English Journey · live pilot

The learner gets *iron out* and *phase out* right. The eight missed verbs return in new sentences alongside *flag up* and *step in*. The approved summary travels without personal answers. Further lessons should use original exercises and material with verified reuse rights.

### 4. Undocumented sales system · proposed integration

“What were net sales by branch last month after returns?” The Dot proposes a dictionary from authorized schemas and examples. A reviewer confirms the definition of net sales. The Artifact drafts a parameterized SQL query for review. Execution would require read-only access and row limits.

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

## Documentation and community

- [Install the Skill or plugin](docs/INSTALL.md) · [Technical guide, tests and detailed examples](docs/GUIDE.md)
- [Architecture](docs/ARCHITECTURE.md) · [Evidence](docs/EVIDENCE.md) · [Roadmap](docs/DISTRIBUTION.md) · [Engineering log](docs/ENGINEERING-LOG.md)
- [Suggest improvements](https://github.com/cesarriat/dot-artifact-bridge/issues) · [Contribute](CONTRIBUTING.md) · [César Riat](https://cesarriat.com) · [MIT](LICENSE)
