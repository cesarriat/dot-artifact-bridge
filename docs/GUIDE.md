# Use cases, costs and technical guide

[Back to overview](../README.md)

Subscription amounts are illustrative scenarios. The local examples use contract v0.3. For event testing follow the [private pilot guide](PUBLICATION-PILOT.md).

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

These are design examples, not a security certification or evidence from real integrations. [Full cost model](ARCHITECTURE.md#economic-rationale) · [Dot and Artifact setup](../kit/README.md).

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

See [economic case](ARCHITECTURE.md#economic-rationale) · [agent and consumer integration](../kit/README.md).

## Use cases — existing applications and potential integrations

### 1. Arandu Legal — Paraguayan legislation (synthetic pilot)

An official-source monitor detects new or changed records. The Dot investigates exceptions, corroborates sources and proposes candidates with URL, identifier and date. The Bridge stores revisions, review state and provenance; the Artifact retains its legal knowledge and reads only approved evidence. News, drafts and social posts are not treated as effective law. Human legal review is required.

**Example:** an official source changes structure; the Dot proposes an alternative page and candidate, the reviewer verifies it, and the Artifact incorporates the approved change on a later refresh. Synthetic fixture `DEMO-ARANDU-001` tests connectivity, not actual law. [Pilot guide](../kit/README.md).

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

The scheduled collector and production tutor adapter remain proposed; a diagnostic English Artifact was tested live via Sheets. See [architecture decisions](ARCHITECTURE.md) and [client prompts](../examples/prompts.md).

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

