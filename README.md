# <img src="assets/Bridge-Cierre-Petroleo-9f866fb0.webp" width="96" height="96" alt="Bridge Projects"> Dot Artifact Bridge

[![Español](https://img.shields.io/badge/Language-Espa%C3%B1ol-blue)](README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Contribute](https://img.shields.io/badge/Contribute-Pull%20requests-purple)](CONTRIBUTING.md)
[![Feedback](https://img.shields.io/badge/Community-Feedback-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Website](https://img.shields.io/badge/Author-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

One AI proposes a change, you review it, and another application can use what you approve. In English Journey, a Dot prepared exercises and a Claude Artifact returned the learner’s mistakes to shape the next lesson.

## Try a budget review in one minute

An assistant adds an extra zero. In **History**, compare the rejected **USD 12,500** with the approved **USD 1,250**. Open **Published** to see which amount another app can read. Try **Cancel** on the pending USD 850 proposal. It stays pending.

Run from a source checkout with Python 3.12 and Tk. The demo uses a temporary local database and needs no account. The stable Windows 0.1.5 download predates this demo.

```sh
cd review-ui
python -m revisar_propuestas --demo-budget --lang en
```

The sender can check `get_record_status(project_id, record_id)` without resubmitting or retrieving the values. A local approval makes a record available. Only the receiving app can confirm import.

[Interactive Archify map in Spanish](docs/bridge.html) · [Decision tests](MATRIZ.md) · [QA instructions](docs/DECISIONS.md). Download the HTML and open it in a browser. Press **R** to trace a route.

## What project do you want to connect, and what should it do for you?

Share this repository link with Claude, ChatGPT or Codex. Keep your existing Dot or Artifact. Bridge collects proposals in an inbox for your review. [Español](README.es.md).

[Accounts and permissions](docs/ASSISTED.md#cuentas) · [Cost comparison](docs/COST-CHECK.md) · The Dot and Artifact can belong to different accounts. Check the authorized browser profile and permissions before reinstalling.

**For assistants receiving this URL** · Ask the question above in the user's language first, unless the goal is known. Follow [START-HERE](START-HERE.md) in the same chat. When asked to install, handle [setup](docs/ASSISTED.md) on the authorized PC using the [stable release](deploy/windows-stable.json). Never ask for screenshots, pasted logs or version choices. Respect Windows security blocks.

Claude can access the local inbox. Assisted mode requires authorized access to the Dot's browser tab. Direct Dot and Artifact access for personal projects is still pending.

### Windows · manual fallback

The installer is unsigned. Keep Windows protection enabled if it blocks setup. [Permissions and Claude plugin](docs/ASSISTED.md).

**[Download Bridge Projects for Windows x64](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/BridgeProjects-0.1.5-Windows.exe)** · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.5/SHA256SUMS.txt) · [Project guide](START-HERE.md) · [Status](STATUS.md)

Upgrade older versions in the same Windows account. If needed, click **Connect Claude Desktop**, quit Claude from the tray and leave Bridge open. Reopen Claude when configured.

Version 0.1.5 includes the Skill, a local MCP server and the **Review proposals** window. The download requires no GitHub account. The installer is unsigned. Automatic setup for a Dot and an Artifact on your own project is still in development.

![Animated diagram of the exchange](assets/bridge-flow-en.gif)

**Why Bridge?** [Costs, integration time and consulting opportunities](#economics).

## Quick start

Optional local example. Skip it if you already have a project.

1. Use your existing 0.1.5 installation or update an older version.
2. Choose a supported local client, select **Connect** and reopen the client.
3. Ask it to “Find my AI Events Radar project. If missing, create it with name, date and source fields. Propose one fictional test event and leave it pending.”
4. Approve or reject the entry in **Review proposals**. Ask the same client to list published records.

[Other platforms and projects](docs/PROJECTS.md) · [English demo](docs/START.md) · [Team architecture in alpha](docs/CONNECTED.md)

## English Journey in practice

The first session scored **2 out of 10**. After a reviewer approved the summary, the Dot wrote eight new sentences for the missed verbs and added two new verbs. The Artifact imported the follow-up lesson.

[Adaptive practice](docs/EVIDENCE.md) · [Manually triggered v0.6 notification](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Automatic v0.7 notification](docs/PUBLICATION-PILOT.md)

In the private v0.7 pilot with synthetic data, the operator reported that approving the summary triggered the Dot notification. The public installer covers the local workflow.

## Use cases — existing applications and potential integrations

### 1. Arandu Legal · source monitoring

The inbox received an alert. Review confirmed that the Artifact needed no change. The operator reports daily transfer is configured.

When a Paraguayan agency moves a legal document, the Dot can propose a new source. A reviewer checks the document, date and legal status before the Artifact uses it in a cited explanation. The pilot used a fictional document. A news story is only a lead.

### 2. Outfit IA · assisted delivery observed

**Delivery test passed.** The Dot produced a fictitious A second project reused Bridge offer and Claude delivered it to the correct inbox for human review. The operator also reported a successful scheduled run. An approved real offer has yet to be observed in the Artifact.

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

<a id="economics"></a>
### The economics of reusing existing subscriptions

If you keep both plans for other reasons, adding one, two or three projects can cost **$0 in additional subscriptions** while capacity lasts. API charges scale with billable usage. Subscription spending can stay flat until you reach a limit.

**Illustrative monthly USD scenario.** The baseline is an estimated $106 in API usage for two projects and $20 per plan. The difference is API spending minus both plans.

| Monthly workload | Estimated API | Two plans with Bridge | Potential difference |
| --- | ---: | ---: | ---: |
| 25% | 26.50 | 40 | −13.50 |
| 50% | 53 | 40 | 13 |
| Baseline (100%) | 106 | 40 | 66 |
| 2× | 212 | 40 | 172 |
| 3× | 318 | 40 | 278 |
| 5× | 530 | 40 | 490 |

Under these assumptions, the costs intersect at about 38% of baseline volume. The projection holds rates and work per unit constant. Capacity at 2× or 5× is unknown. Taxes, infrastructure, maintenance and review are excluded. [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) · [Claude limits](https://support.claude.com/en/articles/9797557-usage-limit-best-practices) · [Measurement guide](docs/COST-CHECK.md).

### How much integration work could you save?

For a small business keeping an app like Arandu Legal up to date, **avoided development hours may be worth more than token savings**.

| Component | From scratch | With Bridge |
| --- | --- | --- |
| Interface | Design and build | Existing Artifact |
| Research | Integrate an agent | Existing Dot |
| Recurring runs | Configure a service | Scheduled tasks |
| Storage | Implement persistence | Local SQLite |
| Human review | Build a UI | Review proposals app |
| Exchange | Custom integration | Bridge inbox |
| Maintenance | Technical team | Operator with technical support |
| Infrastructure | Computer or server | Existing laptop |

At $30 per hour, a hypothetical 40-hour integration costs $1,200. A four-hour setup costs $120. That leaves a potential difference of **36 hours and $1,080** for equivalent scope.

In the [author’s experience](docs/EVIDENCE.md#projects-2026-12-20), connecting Arandu Legal took 77 minutes and 15 messages. Outfit IA reused the installation and took about 22 minutes and 3 messages, **80% fewer messages**. These observations cover connecting existing apps. Building them from scratch remains unmeasured.

### Where is Bridge most useful?

The author’s ratings reflect frequency, reuse and the value of human review. They include proposed applications.

| Use case | Rating | Reason |
| --- | ---: | --- |
| Legislative monitoring | 10/10 | Review changes before applying them |
| Competitive intelligence | 10/10 | Track changes across competitors |
| Public tenders | 10/10 | Classify opportunities and deadlines |
| Local retail news | 10/10 | Match events to nearby stores |
| Fuel prices | 9/10 | Compare regions and flag changes |
| English tutor | 9/10 | Adapt exercises to mistakes |
| Outfit IA | 8/10 | Match offers to recommended garments |
| Sports tracking | 8/10 | Adjust plans to results |
| Occasional questions | 2/10 | One conversation is enough |
| Millions of transactions | 2/10 | Requires dedicated infrastructure |

### A consulting opportunity for fuel retailers

A Dot could research events, weather, municipal news and competitor activity. Bridge would store proposals by area. A commercial manager would review opportunities and a recurring task would update a map in the Artifact with approved information.

The code remains [MIT licensed](LICENSE). Consultants can charge for customization, integration and maintenance within each service’s permissions, usage limits and commercial terms.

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
