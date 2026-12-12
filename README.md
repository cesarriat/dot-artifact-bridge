# Dot Artifact Bridge

**v0.8 alpha · [Private workspaces and review queue](docs/WORKSPACES.md)**

PostgreSQL separates proposals, decisions and publications by organization and project. Reviewers can approve or reject submissions from other accounts. Testing requires a test token issuer. Guided sign-in and event delivery from PostgreSQL remain pending.

**Dot received an autonomous notification in a private pilot.** The new alpha connects summary approval to delivery. Local tests passed with a simulated receiver. Live integrated delivery is pending.

[Try v0.7 on Windows](docs/PUBLICATION-PILOT.md) · [View real v0.6 screenshot](assets/evidence/dot-mcp-event-live-2026-12-11.webp) · [Next milestones](docs/DISTRIBUTION.md#next-milestones)

[![Español](https://img.shields.io/badge/Language-Espa%C3%B1ol-blue)](README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Contribute](https://img.shields.io/badge/Contribute-Pull%20requests-purple)](CONTRIBUTING.md)
[![Feedback](https://img.shields.io/badge/Community-Feedback-orange)](https://github.com/cesarriat/dot-artifact-bridge/issues)
[![Website](https://img.shields.io/badge/Author-C%C3%A9sar%20Riat-black)](https://cesarriat.com)

## Our vision: one Bridge, two AI ecosystems

**Open-source interoperability framework for AI agents and applications.** One contract and one backend; two installation surfaces. The aim is to let users connect existing agents and applications without becoming infrastructure engineers.

| Component | Function |
|---|---|
| **Skill** | Teaches AI how to use the Bridge and follow its rules. |
| **MCP** | Enables information retrieval, data submission and tool execution. |
| **REST** | Processes bulk data without requiring an LLM for every operation. |
| **Bridge** | Stores data, validates, coordinates and controls permissions. |
| **Plugin / extension** | Packages capabilities for easy installation by users. |
| **MCP Events** | Enables Dot workflows to react to compatible events (v0.6 private live pilot verified: signed webhook and autonomous Dot notification). |

### Public distribution — one backend, two packages

```mermaid
flowchart LR
  D["ChatGPT / Dot plugin"] <-->|MCP + OAuth| B["Bridge"]
  A["Claude connector + skill / Artifact"] <-->|MCP + OAuth| B
  W["Deterministic worker"] -->|REST batches| B
  B <-->|review and audit| H["Human reviewer"]
  B -.->|MCP Events pilot verified| D
```

| | OpenAI | Anthropic |
|---|---|---|
| Distribution | ChatGPT/Codex plugin | Claude plugin + MCP connector |
| Components | Skill + MCP | Skill + MCP connector |
| Infrastructure | Same Bridge backend | Same Bridge backend |
| Recommended authentication | OAuth per user, scoped | OAuth per user, scoped |
| Publication | Submit, review, publish | Submit connector and bundle, pair listings, review/publish |

**Target experience:** one landing link, two independently authorized installations, one private Bridge account/project. No Python, manual tunnels or spreadsheet required for the hosted edition. Users retain control of each provider's permissions and of human review. For personal and self-hosted use, the existing alternatives remain available.

The pilot's private tunnel and temporary bearer-authenticated HTTPS adapter are **not** a production or public-directory deployment. The public service needs a stable HTTPS endpoint, OAuth, isolated projects, review/audit, durable storage, and publisher review. Do not build two separate backends. [Distribution roadmap](docs/DISTRIBUTION.md) · [OpenAI submission](https://developers.openai.com/plugins/deploy/submission) · [Claude developer portal](https://claude.ai/directory/manage) · [Claude directory documentation](https://claude.com/docs/directory/publish).

## Live pilot — v0.6 (Dec 11, 2026)

**The synthetic record now travels through our own MCP backend, without Google Sheets.** Dot → private OpenAI tunnel → SQLite → human approval → Dot readback was verified; a separate authenticated HTTP connector read the same publication in Claude chat (owner-reported with local checks). The owner then reported six MCP calls originating in the actual private Artifact runtime, with server-side counters and an exact synthetic feedback hash, leaving the feedback pending. The owner subsequently approved that feedback locally; Dot reported readback and an independent ChatGPT MCP list/get check returned the same session_summary at publication_seq 2, with matching parent ID, missed verb and content hash. **The private bidirectional MCP pilot is closed.** **v0.6 autonomous event pilot: PASS.** In a separate private experiment, one locally generated synthetic event was delivered through a signed webhook (accepted on the first attempt), and the Dot notified the owner with the exact challenge and event ID without polling or a new prompt. MCP status and SHA-256 independently matched. [Live evidence and limitations](docs/EVENT-PILOT.md). The previously verified adaptive Sheets loop remains supported.

![Actual Dot screenshot: subscription and autonomous event notification](assets/evidence/dot-mcp-event-live-2026-12-11.webp)

*Actual screenshot supplied by the maintainer, 11 Dec 2026, Argentina. The spent synthetic challenge and event ID match the independently verified SHA-256 and MCP delivery receipt. No credentials or private endpoints are shown.*

[v0.7 integration implemented in the local pilot. Live validation pending.](docs/PUBLICATION-PILOT.md)

[Engineering log](docs/ENGINEERING-LOG.md) · [Cross-vendor pilot](docs/CROSS-VENDOR-PILOT.md) · [Public distribution roadmap](docs/DISTRIBUTION.md) · [Onboarding skill draft](distribution/skills/bridge-onboarding/SKILL.md)

## Live demo: a tutor that adapts to practice results

Dot proposes ten workplace English exercises; a human approves them; a Claude Artifact imports them, records practice results and returns a summary. After human approval of that summary, Dot generates eight targeted exercises and two new ones; Claude imports the approved follow-up pack. This interactive loop was verified on 2026-12-08 in Argentina (2026-12-09 UTC), using restricted Google Sheets. No additional inference API key or public server was needed.

**[Google Sheets kit](kit/README.md)** · **[Run the local service](#quick-start)** · [Pilot evidence](docs/EVIDENCE.md)

### Prerequisites for Google Sheets (before the bootstrap)

1. In ChatGPT, open **Plugins / Apps → Google Drive → Connect**; sign in with the Google account that owns or can edit the test Sheet. [Official setup](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt).
2. In Claude, enable **+ → Connectors → Google Sheets** and authorize the account that can access the same file. [Official setup](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Allow the connector in the Artifact runtime when requested.
3. Use a **restricted** test spreadsheet; verify each runtime can read the challenge and append to its own input tab. A connected chat does not prove the Dot or Artifact has the same tools. If write access fails, check account, scopes and runtime availability, and report the error. Do not make the sheet public to bypass access controls.

No custom MCP server or inference API key is required for this personal transport.

## Portable kit — one contract, multiple transports

**Provider- and transport-independent architecture.**
- Google Sheets for users without infrastructure.
- Existing MCP servers to reuse third-party services.
- REST for deterministic bulk operations.
- A dedicated Bridge for advanced control and governance.

[Start with the kit](kit/README.md) · [Copyable bootstrap](BOOTSTRAP.md) · [Download skill](kit/dot-artifact-bridge.zip) · [Apps Script validator](kit/apps-script/Code.gs)

The kit defaults to restricted access and explicit human approval; a link does not install connectors. Local adapter and hash tests passed; the Apps Script menu and restricted-Sheet Dot submission/human approval now work in a real account; restricted Artifact import and summary writeback have also been observed (persistent rows independently checked); the adaptive second pack was generated and imported successfully; independent reproduction remains pending. The historical live pilot used a different permission configuration.

![Animated data flow: Dot, Bridge and Artifact](assets/bridge-flow-en.gif)

**v0.4 kit · v0.3 protocol · REST-first, connector-first for personal use.** Created by César Riat; independent, not affiliated with OpenAI or Anthropic. [Specification](docs/SPEC.md) · [QA and live evidence](docs/EVIDENCE.md).

| Verified capability | Status |
|---|---|
| Dot reads GitHub | ✅ Observed |
| Dot → Google Docs → Claude diagnostic Artifact | ✅ Write independently checked; Artifact read reported by author |
| Dot → Sheets → English Artifact → Sheets → Dot | ✅ Live round trip: human-approved 10 exercises, matching receipt and Dot acknowledgement independently verified |
| Dot → restricted Sheet → Apps Script human approval | ✅ 10-item pack, matching challenge, owner-only permissions, approved publication verified (2026-12-08 Argentina) |
| Restricted Sheet → Claude Artifact → Feedback | ✅ Import receipt and pending 10-item session summary matched the approved pack and challenge; no public link permission (runtime reported by owner) |
| Restricted adaptive loop: Artifact → Dot → Artifact | ✅ Approved summary → 8/8 targeted + 2/2 new, no repeated exercise sentences, matching second import receipt |
| Local v0.4 SQLite + REST/MCP (protocol v0.3) | ✅ 16 tests; separate Python clients, not vendor products |
| Dot → custom MCP → SQLite → human review → Dot | ✅ Private synthetic pilot, direct readback and matching ID/seq 1 |
| Claude chat → authenticated HTTP MCP → same SQLite | ✅ Owner-reported live readback, matching record; access tests 401/404 |
| Claude Artifact → custom MCP → SQLite feedback | ✅ Owner-reported runtime: six HTTP calls; pending synthetic summary, exact expected hash, no approval |
| Approved Artifact feedback → Dot | ✅ Human review reported; Dot readback reported; independent MCP list/get confirmed seq 2 and exact feedback hash |
| MCP Events | ✅ One real private subscription, accepted webhook and autonomous Dot notification verified; six offline tests |
| Unattended operation, production OAuth/isolation, public plugin distribution | ⏳ Pending |

No inference API key used in these pilots; subscription quotas and infrastructure costs still apply. No public production endpoint. The two original pilots were ultimately link-editable; only non-sensitive test content was used. The English pilot succeeded after the owner enabled link editing; it is not a secure production channel. [Original pilot](docs/EVIDENCE.md). [Try locally](#quick-start).


[Architecture and economics](#multi-project-architecture-one-bridge-many-applications) · [First Dot setup](quickstart-drive/README.md) · [Cost comparison](docs/ARCHITECTURE.md#economic-rationale)

## The problem

A persistent research agent can gather information, while an existing AI application can teach, analyze or answer questions. They should not exchange every raw page through an LLM. This bridge gives them a common, review-gated data layer without assuming direct vendor-to-vendor APIs.

| Layer | Responsibility |
|---|---|
| Scheduled worker (planned) | Source allowlist, API/RSS first, permitted scraping, change detection, deduplication, REST batches |
| Bridge (implemented locally) | Shared SQLite store, deterministic validation, pending/rejected/published states, bounded MCP results |
| Dot (planned client) | Research exceptions, semantic curation, propose concise evidence through MCP |
| Independent reviewer | Verify provenance, rights and suitability; approve or reject via REST |
| Artifact (planned client) | Read approved evidence through MCP if supported; preserve existing LLM, UI and retrieval |
| Optional events (planned) | Notify eligible, authorized agents with IDs; no assumption of automatic Artifact execution |

**REST for bulk deterministic operations, MCP for selected agent interactions.** MCP is a protocol, not a model and not inherently a token bill. Large tool responses still consume model context. A second Dot acting solely as an MCP proxy adds another agent execution without clear benefit; use a conventional service as the MCP server. REST can also be invoked without a model.

## Why combine Dot + Bridge + Artifact?

Compare complete solutions, not only a scraper versus an agent. Costs are personal subscription references; integration capabilities depend on eligibility, permissions and implementation. **The combined system is not claimed to be connected in production.**

| Alternative | Monthly base cost | What it provides | Missing capabilities / limitation |
|---|---:|---|---|
| Dot only (eligible Plus) | $20 | Proactive research, delegated work, reasoning, notifications | Not by itself a specialized app or multi-user data service with a stable contract |
| Artifact only (Claude Pro) | $20 | Specialized UI, logic, explanation, authorized connectors | Can query data; an Artifact does not guarantee continuous monitoring or ingestion while closed. Claude also offers scheduled tasks outside Artifacts |
| **Dot + Bridge + Artifact** | **$40 + infrastructure** | Research + UI + designed shared data, review, isolation and portability | Requires security, hosting, connector validation and measurement; no merged quotas or guaranteed MCP eligibility |
| One premium subscription | $100 reference | Higher capacity/quotas and provider features; some plans include API credits | Does not automatically provide cross-vendor interoperability or a data backend |
| Custom API(s) | Metered, variable | Programmatic automation, model control, traces, scaling and operational guarantees as implemented | Usage billing, engineering, operations, security, hosting and UI; may win at low or high volume depending on rates |
| Script + Artifact, no Dot | $20 + infrastructure | Deterministic ingestion and specialized UI | Manual exception handling or another agent; may be optimal for stable sources |

**Recommendation:** for a personal pilot already using both products, start with the two $20 plans if eligible; add a Bridge for reuse across projects and vendors. Use REST/collectors for stable sources and reserve the Dot for ambiguity. Do not buy extra capacity before measuring. For a production multi-user product, use authorized APIs when subscriptions/environments do not meet requirements; the architecture remains valid with alternative agents and interfaces.

A $100 plan may be better when capacity or an exclusive feature is the bottleneck. A metered API may cost less than $40 for small workloads or inexpensive models. The claimed advantage is **separating the data and reasoning planes and reusing results**, not evading inference charges or turning personal subscriptions into unlimited APIs.

| Project | Dot proposes | Bridge stores | Artifact presents |
|---|---|---|---|
| Arandu Legal (pilot) | Primary sources, changes, alerts, exceptions | Reviewed versions, references, state | Legal RAG and cited explanations |
| Outfit IA | Discover clothing offers; verify price and availability | Reviewed offers, URLs, currency, timestamp, deduplication | Simulate outfits and matching gaps |
| English Journey | Reusable material and skills | License evidence, candidates, reviewed original exercises | Tutor, practice and feedback |
| Undocumented sales platform (potential) | Authorized schema discovery and mapping validation | Dictionary, contracts and versions | Natural language to controlled SQL |

These are design examples, not a security certification or evidence from real integrations. [Full cost model](docs/ARCHITECTURE.md#economic-rationale) · [Dot and Artifact setup](quickstart-drive/README.md).

## Multi-project architecture: one bridge, many applications

**Architecture decision (v0.4 experimental; server remains localhost-only).** The bridge is domain-neutral. Arandu Legal is the first synthetic integration pilot, not a dependency; English Journey is the first real-content pilot. An English tutor, an outfit planner, retail intelligence or other application can reuse the same contract.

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

| Layer | Domain neutral | Project specific |
|---|---|---|
| Collector | Scheduling, HTTP caching, retries, dedupe | Source allowlist, locale, crawl permissions, parsing |
| Bridge | Jobs, tenant/project isolation, schemas, review state, version cursor, audit | Project registry, schema version and policy |
| Agent | Research workflow, bounded tools, exception handling | Language, jurisdiction, source credibility, task criteria |
| Consumer | Pull approved deltas, idempotent receipts, last-good rollback | Legal RAG, outfit simulation, exercises, query interface |

A project is identified by a server-authorized `project_id`. Do not authorize access based on a client-supplied string. Production must enforce separate reader, collector, agent and reviewer identities, rate limits and least privilege. The current code does **not** implement multi-tenant security.

### Why not just use a scraper or just an LLM?

| Approach | Best at | Main limitation |
|---|---|---|
| Script only | Stable RSS/API, downloading, checksums, exact formats, repeatable cheap operations | Breaks on changed HTML/selectors; a new country may require new sources, laws, language and mapping |
| LLM only | Ambiguous research, changed websites, cross-language understanding, classification | Repeated inference, variable results; cannot guarantee correctness, rights, availability or uninterrupted operation |
| **Hybrid (preferred)** | Scripts for stable paths, LLM for exceptions/discovery, review for sensitive decisions | Requires a maintained data contract and measured failure/review workflow |

Changing jurisdiction is not solved just by a prompt: configure official source lists and language, validate classifications and rights with local expertise, run regression tests and keep sources and retrieval isolated. Treat web content as untrusted data, never agent instructions; no credential use or unrestricted browsing. If a stable API exists, do not call the model merely to fetch it. An LLM should propose a new adapter, not silently modify production. The legal pilot never publishes automatically from social media.

### What the Artifact waits for

The Artifact does **not** wait for a direct message from a Dot. A durable server stores changes. On open/refresh or a verified runtime-supported scheduled adapter, pull only approved changes after a cursor; fetch cited records on demand; verify schema/project/version; apply atomically; acknowledge after success; retain last-good state on failure. Event notification is optional and contains only project ID/cursor, not raw documents. No claim that Claude Artifacts automatically wake on events.

See [economic case](docs/ARCHITECTURE.md#economic-rationale) · [agent and consumer integration](quickstart-drive/README.md).

## Use cases — existing applications and potential integrations

### 1. Arandu Legal — Paraguayan legislation (primary pilot)

An official-source monitor detects new or changed records. The Dot investigates exceptions, corroborates sources and proposes candidates with URL, identifier and date. The Bridge stores revisions, review state and provenance; the Artifact retains its legal knowledge and reads only approved evidence. News, drafts and social posts are not treated as effective law. Human legal review is required.

**Example:** an official source changes structure; the Dot proposes an alternative page and candidate, the reviewer verifies it, and the Artifact incorporates the approved change on a later refresh. Synthetic fixture `DEMO-ARANDU-001` tests connectivity, not actual law. [Pilot guide](quickstart-drive/README.md).

### 2. Outfit IA — recommendations and offers

[Outfit IA (public repository)](https://github.com/All-Aideas/outfit) is a wardrobe assistant that classifies garments with AI and builds outfits using explainable style rules, occasion and availability. Its wardrobe lives in the browser (IndexedDB). It is a Bridge consumer, not a core dependency.

1. **Artifact → Bridge:** with user consent, share only a structured shopping need (category, color, size if needed, budget, currency and market). Do not export the entire wardrobe, photos or personal history.
2. **Bridge → Dot:** queue an offer-discovery job. The Dot finds options at permitted retailers, verifies price, currency, availability, URL and observation time; separates shipping and flags uncertainty. No purchases, retailer sign-in or circumvention.
3. **Dot → Bridge:** submit deduplicated candidates for review, including source and verification time. Prices may change; availability is not guaranteed.
4. **Bridge → Artifact:** the user accepts the options; the Artifact refreshes approved items and uses its existing style engine to simulate how they match owned garments. Hypothetical items never become real wardrobe entries until explicit confirmation of acquisition.

This is a **proposed integration**, not an implemented feature or verified real-account test. The Outfit repository is public; access to the published Artifact depends on its sharing settings and has not been independently verified.

### 3. English Journey — English tutor

An English-learning Artifact explains grammar, vocabulary and exam-style skills. A scheduled collector monitors rights-cleared English guides, public-domain books and explicitly reusable learning materials. The Dot classifies changes, identifies promising examples and proposes short learning items; the Artifact generates **original** exercises from reviewed material.

1. Prefer official feeds, APIs and permitted bulk downloads. Crawl only allowlisted sources whose terms permit automation; respect rate limits and robots rules. Do not bypass logins, paywalls or access restrictions.
2. Deduplicate and retain source URL, title, edition, author, license, jurisdiction, timestamp, rights evidence and source hash in the future production schema.
3. Treat unknown rights as a block, not approval. Publicly accessible is not public domain. A public-domain edition in one country may not be public domain elsewhere; translations, notes, audio and newer editions may have separate rights. Follow the specific reuse terms and required attribution.
4. Do not copy protected commercial exam questions, past papers, answer keys or prep books; link learners to official pages and generate original questions targeting the general skill. Do not imitate a specific protected item. No external exam corpus is shipped here.
5. Human review checks rights, provenance and English quality before publication. The learner sees the source and an original exercise. An approved record is not a legal guarantee.

**Example (original demonstration):** “I was about to leave when the phone rang.” The tutor can explain *be about to + verb*, ask the learner to write a new sentence, and give feedback. This is not a real exam question. The fixture uses a placeholder source, not a scraped URL.

Potential sources to evaluate: [Project Gutenberg copyright guidance](https://www.gutenberg.org/help/copyright.html) and [automation policy](https://www.gutenberg.org/policy/robot_access.html) (use permitted mirrors/routes, not human-facing crawling); [Creative Commons public domain tools](https://creativecommons.org/public-domain/). Check each individual work and target jurisdiction. This repository does not import these datasets.

The scheduled collector and production tutor adapter remain proposed; a diagnostic English Artifact was tested live via Sheets. See [architecture decisions](docs/ARCHITECTURE.md) and [client prompts](examples/prompts.md).

### 4. Potential: natural-language queries for an undocumented sales platform

A business owns a sales platform with poorly documented interfaces and data models. With explicit owner authorization and a read-only sandbox, the Dot explores observable behavior, interviews, permitted exports and metadata; proposes a data dictionary and verifiable mappings. This is **authorized** discovery or reverse engineering, not vulnerability hunting, control bypass, secret extraction or accessing a third-party system.

The Bridge versions contracts, evidence, relationships, tests and schema changes. An Artifact provides a natural-language interface that transforms a verbose question into a parameterized read-only query proposal and explains assumptions. Example with **fictional tables and columns**:

> “Show how much each branch sold last month, excluding returns, ranked from highest to lowest.”

```sql
SELECT branch_id, SUM(net_amount) AS net_sales
FROM sales_demo
WHERE sold_at >= :start_date AND sold_at < :end_date
  AND is_return = FALSE
GROUP BY branch_id
ORDER BY net_sales DESC
LIMIT 100;
```

This query is illustrative, not a discovered schema. Validate the actual semantics of returns, dates, currency and permissions; if a field is missing, ask rather than invent. A trusted backend enforces allowlisted tables/columns, parameters, limits, timeout, read-only identity and AST validation; **never execute arbitrary model-generated SQL directly**. No personal or real transaction data in this demo.

**Why combine them:** an Artifact alone can translate text into SQL but does not automatically maintain a verified, current contract; a Dot alone can discover mappings but lacks a stable governed UI for users. The Bridge preserves the research so each query need not rediscover the platform. One subscription may suffice when documentation is stable or the provider offers both capabilities. Without authorization or legitimate metadata access, this case is not viable. This is a potential use case, not implemented functionality.

## When to use it — and when not to

| Situation | Reasonable choice |
|---|---|
| Frequently changing data, heterogeneous sources, exceptions, multiple apps reusing evidence | Bridge + agent + consumer with incremental refresh and review |
| One-off task, PDF summary, simple question or occasional lookup | Chat/Dot/Artifact alone; a bridge adds friction |
| Stable documented API and predictable transformation | Script/API + app; no agent needed |
| Static tutorial or utility | Artifact or conventional app alone |
| Very low volume and inexpensive API, or a single provider covers the workflow | One plan or direct API may cost less |
| Mission-critical service, high concurrency, strict real time or contractual SLA | Authorized APIs and a proper backend; do not rely on personal quotas |
| Sensitive data, unverifiable permissions or prohibited transfer | Do not integrate until governance is resolved; consider local processing |
| Unauthorized sources, unverifiable evidence or substantial legal uncertainty | Do not automate publication; specialized review or discard |
| No capacity to maintain data contracts, review or authentication | Simplify. Two connected models do not solve governance |

**Decision rule:** if sharing and refreshing data across domains costs more than working independently, do not use this architecture. $40 is a personal subscription baseline before infrastructure/tax/API/review, not guaranteed capabilities or throughput. Measure cost per approved result, latency, quality, maintenance and coverage.

## Quick start

Python 3.12+, no inference API keys. Clone the repository and run:

```bash
python -m venv .venv
source .venv/bin/activate
# PowerShell: .venv\Scripts\Activate.ps1
pip install -e '.[test]'
make demo
```

`make demo` runs an isolated temporary-database example (or `python examples/run_local_demo.py`). Start REST/MCP with `make serve` or `python -m uvicorn dot_artifact_bridge.service:app --host 127.0.0.1 --port 8000`. Tests: `make test` or `python -m pytest`. Docker: `docker build -t dot-artifact-bridge .` then `docker run --rm -p 127.0.0.1:8000:8000 dot-artifact-bridge`.

REST docs: http://127.0.0.1:8000/docs · MCP Streamable HTTP: http://127.0.0.1:8000/mcp · Health: http://127.0.0.1:8000/health

**Localhost only:** no authentication or server-enforced client roles. Do not expose through tunnels or the Internet or use private data. SQLite: `bridge-v03.sqlite3` or `BRIDGE_V03_DB`. Package v0.4 retains protocol v0.3 and v3 routes.

### Try a local example

```bash
curl -s -X POST http://127.0.0.1:8000/v3/candidates \
  -H 'Content-Type: application/json' -d @examples/english-phrasal-pack.json
curl -s 'http://127.0.0.1:8000/v3/published?project=english-journey'
# Copy id from submission response:
ID=YOUR_RECORD_ID
curl -s -X POST "http://127.0.0.1:8000/v3/review/$ID?approved=true"
curl -s "http://127.0.0.1:8000/v3/published/$ID"
```

Use a fresh database for an empty published list. Exact duplicates are idempotent. MCP Inspector or the official Python client can exercise the local endpoint. The local reviewer is simulated, not a production authorization mechanism.

| REST | Purpose |
|---|---|
| POST /v3/candidates | Submit candidate |
| POST /v3/candidates/batch | Atomic batch of 1–100 |
| GET /v3/pending?project=... | Pending records |
| POST /v3/review/{id}?approved=true | Approve/reject |
| GET /v3/published?project=... | Approved records after cursor |
| GET /v3/published/{id} | Full approved record |

| MCP | Intended role (not enforced in local demo) |
|---|---|
| propose | Curator submits candidate; compact receipt |
| published_metadata | Consumer reads approved metadata (up to 20) |

## Reproducible tests and measurement

`make test` exercises validation, duplicates, batch atomicity, pending isolation and REST/MCP on loopback. [Historical v0.2 benchmark](CHANGELOG.md): 20 synthetic records, 8,000 evidence characters each; compact JSON was 5,059 bytes vs 165,731 bytes full (96.95% fewer serialized bytes). Not measured tokens, money or latency. This measurement is not attributed to v0.4.

## Prerequisites for production integration (private synthetic integration tested)

1. Dot: adult user, Plus account and eligible region; open [Dots](https://chatgpt.com/dots) in the personal workspace. If creation is not available, do not upgrade before checking eligibility.
2. Bridge: deploy an **authenticated and authorized** version, not this local demo; HTTPS URL, OAuth/least-privileged identities, project isolation, durable database, review, audit and security tests. This repository has no deployed remote endpoint.
3. Dot side: verify allowed connector. The private tunnel has been tested with a real Dot submission and approved readback. Use only the scoped synthetic pilot until production isolation is implemented. Tested fallback: Google Drive/Sheets connector; neither pilot proves unattended execution.
4. Artifact side: editable duplicate, compatible remote connector (Claude Pro supports connectors in Artifacts), approved-read tools and bounded pending feedback submission; the specific private runtime has now been reported tested. Do not assume background execution.
5. Acceptance: Dot produces synthetic candidate; Bridge records pending; Artifact cannot show it; independent reviewer approves; Artifact refreshes and shows same ID; test retry, retirement and cross-project isolation. Only then enable a recurring task and measure cost.

For shared Artifacts, each visitor normally authorizes their connected apps; never publish credentials or depend on owner access. The Python tests exercise the contract; the live Sheets pilot and separate private direct-MCP pilot offer complementary evidence.

## Connecting real clients: roadmap

- [x] Local REST + MCP service, state gate and tests.
- [x] Bounded agent responses and reproducible synthetic benchmark.
- [x] Real Dot: public README + fixture readback, checked against original JSON (no writes or scheduled tasks).
- [x] Real pilot: Dot writes to Drive and diagnostic Artifact reads the new value on refresh ([evidence](docs/EVIDENCE.md)).
- [x] English Journey live: approved pack imported in Claude Artifact, receipt returned to Dot and independently checked ([QA](docs/EVIDENCE.md)).
- [ ] Authenticated HTTPS, OAuth, role enforcement, audit, rate limits, security tests and durable hosting.
- [ ] Rights-aware source policy, collector, document versioning and ingestion.
- [x] Private Dot MCP submission and readback; Claude custom connector and actual Artifact runtime import/write (runtime reported with server evidence). Account/workspace support varies.
- [x] Same approved synthetic ID read in both clients; Artifact feedback submitted as pending.
- [x] Human approves synthetic feedback; Dot reads publication 2; independent ChatGPT MCP list/get confirms the record. Cost and learning quality are separate future measurements.
- [x] Isolated synthetic MCP Events prototype: subscription, outbox, signed delivery, retries; six offline tests.
- [x] Verify actual Dot subscription and autonomous notification (one private synthetic event).
- [ ] Validate v0.7 integrated delivery, renewal and cancellation live.
- [ ] Artifact's existing RAG or refresh adapter; incremental index and last-good rollback.

Official references: [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [OpenAI MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server), [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Claude Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), [Claude custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Verify current feature availability before deployment.

[QA report v0.2.1](CHANGELOG.md)

## Community

[Open an issue](https://github.com/cesarriat/dot-artifact-bridge/issues/new/choose) · [Suggest a pull request](https://github.com/cesarriat/dot-artifact-bridge/pulls) · [Contributing guide](CONTRIBUTING.md) · [Security](SECURITY.md)

Technical critique, alternative architectures, reproducible experiments and translations are welcome, in English or Spanish. Please do not include protected books, exam questions or secrets in issues or pull requests.

**Author and contact:** [César Riat — cesarriat.com](https://cesarriat.com). MIT applies to original project code and documentation, not third-party sources or vendor trademarks.
