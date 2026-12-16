# Technical guide and pilot history

[Overview](../README.md) · [Install Bridge Onboarding](INSTALL.md) · [Current plan](DISTRIBUTION.md)

## Optional Google Sheets transport

The adaptive English Journey pilot used the [Sheets kit](../kit/README.md). Only this route requires the steps below. The onboarding plugin and your own MCP connector can work without Google.

### Prerequisites for Google Sheets (before the bootstrap)

1. In ChatGPT, open **Plugins / Apps → Google Drive → Connect**; sign in with the Google account that owns or can edit the test Sheet. [Official setup](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt).
2. In Claude, enable **+ → Connectors → Google Sheets** and authorize the account that can access the same file. [Official setup](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors). Allow the connector in the Artifact runtime when requested.
3. Use a **restricted** test spreadsheet; verify each runtime can read the challenge and append to its own input tab. A connected chat does not prove the Dot or Artifact has the same tools. If write access fails, check account, scopes and runtime availability, and report the error. Do not make the sheet public to bypass access controls.

No custom MCP server or inference API key is required for this personal transport.

## Historical pilot evidence

**v0.4 kit · v0.3 protocol · REST-first, connector-first for personal use.** Created by César Riat; independent, not affiliated with OpenAI or Anthropic. [Specification](SPEC.md) · [QA and live evidence](EVIDENCE.md).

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

No inference API key used in these pilots; subscription quotas and infrastructure costs still apply. No public production endpoint. The two original pilots were ultimately link-editable; only non-sensitive test content was used. The English pilot succeeded after the owner enabled link editing; it is not a secure production channel. [Original pilot](EVIDENCE.md). [Try locally](#quick-start).


[Architecture and economics](../README.md#multi-project-architecture-one-bridge-many-applications) · [First Dot setup](../kit/README.md) · [Cost comparison](ARCHITECTURE.md#economic-rationale)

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

`make test` exercises validation, duplicates, batch atomicity, pending isolation and REST/MCP on loopback. [Historical v0.2 benchmark](../CHANGELOG.md): 20 synthetic records, 8,000 evidence characters each; compact JSON was 5,059 bytes vs 165,731 bytes full (96.95% fewer serialized bytes). Not measured tokens, money or latency. This measurement is not attributed to v0.4.

## Prerequisites for production integration (private synthetic integration tested)

1. Dot: adult user, Plus account and eligible region; open [Dots](https://chatgpt.com/dots) in the personal workspace. If creation is not available, do not upgrade before checking eligibility.
2. Bridge: deploy an **authenticated and authorized** version, not this local demo; HTTPS URL, OAuth/least-privileged identities, project isolation, durable database, review, audit and security tests. This repository has no deployed remote endpoint.
3. Dot side: verify allowed connector. The private tunnel has been tested with a real Dot submission and approved readback. Use only the scoped synthetic pilot until production isolation is implemented. Tested fallback: Google Drive/Sheets connector; neither pilot proves unattended execution.
4. Artifact side: editable duplicate, compatible remote connector (Claude Pro supports connectors in Artifacts), approved-read tools and bounded pending feedback submission; the specific private runtime has now been reported tested. Do not assume background execution.
5. Acceptance: Dot produces synthetic candidate; Bridge records pending; Artifact cannot show it; independent reviewer approves; Artifact refreshes and shows same ID; test retry, retirement and cross-project isolation. Only then enable a recurring task and measure cost.

For shared Artifacts, each visitor normally authorizes their connected apps; never publish credentials or depend on owner access. The Python tests exercise the contract; the live Sheets pilot and separate private direct-MCP pilot offer complementary evidence.

## Connecting real clients: roadmap

The [current plan](DISTRIBUTION.md) supersedes these historical priorities.

- [x] Local REST + MCP service, state gate and tests.
- [x] Bounded agent responses and reproducible synthetic benchmark.
- [x] Real Dot: public README + fixture readback, checked against original JSON (no writes or scheduled tasks).
- [x] Real pilot: Dot writes to Drive and diagnostic Artifact reads the new value on refresh ([evidence](EVIDENCE.md)).
- [x] English Journey live: approved pack imported in Claude Artifact, receipt returned to Dot and independently checked ([QA](EVIDENCE.md)).
- [ ] Authenticated HTTPS, OAuth, role enforcement, audit, rate limits, security tests and durable hosting.
- [ ] Rights-aware source policy, collector, document versioning and ingestion.
- [x] Private Dot MCP submission and readback; Claude custom connector and actual Artifact runtime import/write (runtime reported with server evidence). Account/workspace support varies.
- [x] Same approved synthetic ID read in both clients; Artifact feedback submitted as pending.
- [x] Human approves synthetic feedback; Dot reads publication 2; independent ChatGPT MCP list/get confirms the record. Cost and learning quality are separate future measurements.
- [x] Isolated synthetic MCP Events prototype: subscription, outbox, signed delivery, retries; six offline tests.
- [x] Verify actual Dot subscription and autonomous notification (one private synthetic event).
- [x] [Private v0.7](PUBLICATION-PILOT.md) approval and autonomous Dot response reported.
- [ ] Verify cancellation and sustained renewal.
- [ ] Artifact's existing RAG or refresh adapter; incremental index and last-good rollback.

Official references: [Dots](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [OpenAI MCP](https://developers.openai.com/api/docs/guides/custom-mcp-server), [MCP Events](https://developers.openai.com/plugins/build/mcp-events), [Claude Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), [Claude custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Verify current feature availability before deployment.

[QA report v0.2.1](../CHANGELOG.md)

