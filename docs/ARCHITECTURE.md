# Architecture decision record — REST-first, MCP at the edge

Author: César Riat (proposed project). Date: 2026-12-08. Status: proposed reference architecture; local v0.4 package with v0.3 protocol; verified connector pilot via Sheets, direct vendor-to-server integration and production controls unverified.

## Decision

Use a deterministic core application with one shared service layer, a REST interface for code and a thin MCP adapter for AI clients. Use one personal Dot (or any compatible agent) as an exception researcher, not as a server, message broker, crawler fleet or authorization authority. Claude Artifact remains the UI/LLM/RAG client. Do not migrate existing model logic without a reason.

```mermaid
flowchart TD
  D[Dot: research exceptions] <-->|Compact MCP tools| G[MCP adapter]
  A[Claude Artifact] <-->|MCP queries| G
  G <--> S[Core service layer]
  W[Scheduler and workers] <-->|REST or queue| S
  S <--> P[(PostgreSQL + document metadata)]
  S --> R[Review gate and index worker]
  R --> I[(Versioned corpus and RAG index)]
  I --> S
  W <-->|HTTP RSS official APIs| F[Public sources]
```

In a modular monolith the REST and MCP entrypoints invoke service functions directly; avoid a second HTTP hop. If independent deployment or trust boundaries become necessary, the MCP gateway calls the same service over authenticated REST. The architecture is REST-first at system boundaries, not REST-only. Do not require arbitrary network fetch from a hosted Artifact; its documented custom MCP connector is the integration path. Direct REST is suitable for a standalone web app with a secure backend. No claim that a Dot exposes an inbound MCP listener or that a personal account can create a fleet of independent Dots.

## Control vs data plane

- Data plane: deterministic HTTP/RSS/API collection, conditional fetching, rate limits, source allowlists, parsing, normalization, hash dedupe, file storage, metadata, classification rules, batch jobs, indexing, metrics and retries. Embedding model usage is not free; count it separately. Update only changed content.
- Agent plane: ambiguous evidence, conflicting dates, missing primary sources, high-impact categorization and human-facing explanation. Call on demand, on a scheduled queue check or via approved MCP Events subscription. An agent may propose; a trusted backend and reviewer decide publication.
- MCP server: schemas, role-specific tools, compact results, auth and protocol errors. No model required. Tool annotations are not security controls.
- Artifact: search, presentation, citations and existing LLM/RAG. Read selected excerpts or ask backend for top-k retrieval, not whole corpus. No claim that MCP can write to internal Artifact storage or trigger a refresh while closed.

## Why not two Dots or a Dot as MCP server?

A second LLM introduces a new model boundary, additional context/round trips, nondeterministic decisions, difficult retries, quotas and identity management, without adding value to transport. A personal Dot is a managed client, not a documented public always-on server runtime. Business Standard and Enterprise document one personal Dot per member; independent multi-Dot provisioning API is unverified. Multiple distinct agents may be worthwhile if independent reasoning has measurable value, but deterministic storage and transport must remain external. Separate roles are not necessarily separate agents.

## Alternatives

| Option | Inference spend | Reliability/operations | Decision |
|---|---|---|---|
| All collection and communication via agents | High relative to equivalent scripted pipeline | Harder to replay, model/context limits | Reject as default |
| Dot 1 -> Dot 2 -> Artifact | Extra model hop | Cascading failures and unclear provisioning | Reject |
| REST only | Minimal protocol context; direct code does not invoke a model | Strong for conventional apps, hosted Artifact connectivity unverified | Use for deterministic workers, not sole AI interface |
| MCP only, called entirely by scripts | No inherent inference cost; protocol overhead | Viable, may be unnecessary for bulk application endpoints | Optional |
| REST/deterministic core + MCP adapter | Model only for semantic work; compact results | Clear policy, monitoring and fallback | Recommended for this scope |

## Agent tool contract

Historical v0.2 tools (not current API): `submit_candidate`, `list_pending`, `get_pending`, `list_published`, `get_published`. Lists cap at 20 metadata entries and signal truncation; detailed excerpt is at most 2,000 characters; submit returns receipt without echoing evidence. REST batch ingestion is atomic up to 100 candidates and returns IDs and duplicate counts. Exact normalized payload dedupe is a demo, not a complete source/version dedupe. Local tool visibility is not scoped; production needs per-principal enforcement. Bulk reads in REST use a bounded limit; production needs cursor pagination, versioning and a real evidence retrieval interface. Character limits are not token limits.

Proposed production tool set by principal (do not expose all tools to everyone):
- Dot researcher: `claim_research_jobs(max_jobs)`, `fetch_evidence_excerpt(id)`, `submit_findings(job_id, findings)`, `report_blocker(job_id, reason)`.
- Artifact reader: `search_corpus(query, top_k, filters)`, `get_citation(id)`, optionally `request_research(question, scope)`, `get_job_status(id)` for authenticated authorized users.
- Human review role: review through authenticated UI/REST. Dot cannot promote evidence, set legal status or change policy. Separate service account for index worker.

REST routes (future beyond local routes in GUIDE.md): `POST /v1/ingestion/batches`, `POST /v1/jobs`, `GET /v1/jobs/{id}`, `POST /v1/jobs/{id}/claim`, `POST /v1/jobs/{id}/complete`, `POST /v1/reviews`, `GET /v1/corpus/changes?cursor=...`, `POST /v1/corpus/search`. Return 202 for queued work; durable IDs, bounded payloads, auth scopes, idempotency keys, structured errors, audit logs and pagination. Batch operations use appropriate transaction and retry semantics. Do not route full documents through a model to copy data.

## Bidirectional events (future, not implemented v0.2)

```mermaid
sequenceDiagram
  participant A as Artifact
  participant B as Bridge
  participant D as Dot
  A->>B: request_research
  B->>B: Persist job + outbox atomically
  B-->>D: Signed MCP event research.requested
  D->>B: Claim job + fetch bounded evidence
  D->>B: Submit findings
  B->>B: Reviewer approves; index worker publishes
  A->>B: Read job status / retrieve citation
  B-->>A: Published outcome
```

MCP Events is a draft extension documented in ChatGPT Work and Dots subject to eligibility. Do not equate it with arbitrary webhook execution or guaranteed 24/7 uptime. User must authorize subscription; server advertises events and implements `events/list`, `events/subscribe`, `events/unsubscribe` on authenticated endpoint. Store principal, filters, callback secret, expiration. Enforce HTTPS, validate destinations and callback verification; reject private/internal destinations and redirects, protect secrets, sign events, bounded retry with fresh signatures, stable IDs, replay controls and dead-letter queue. Thin event payload: eventId, event name, job ID, timestamp; details retrieved by scoped tools. Use a transactional outbox to avoid losing a committed job. Idempotent lease/claim ensures duplicates or out-of-order events do not duplicate research. Polling fallback means the Dot performs scheduled MCP calls; it is not a claim that the MCP Events extension itself supports polling. Artifact can read status when opened/refreshed; no confirmed inbound events support.

## Cost and performance

Example scenario (not a forecast): 1,000 source checks/day; 950 unchanged; 50 changed; 10 ambiguous. A naive architecture might send 1,000 records into a model; the proposed architecture sends only selected evidence for 10 ambiguous cases, while the deterministic path handles all 1,000 checks. That is 99% fewer *records routed to the exception agent* under this assumption, not 99% lower total token cost. Other LLM calls (question answering, embeddings, semantic classifier) still need measurement. Batch 10 anomalies per task where appropriate. Rate-limit jobs per day, cap context, use structured schemas, avoid raw HTML, dedupe, cache and reuse results. If using a programmable API, evaluate deferred tool loading/allowed_tools, programmatic tool calls and prompt caching as supported. Do not assume those flags are user-configurable in a managed Dot/Artifact.

Historical v0.2 benchmark (see [changelog](../CHANGELOG.md)). Uses 20 synthetic records, compares compact JSON output against full evidence output. Bytes are a transport/context-volume proxy only; not real model tokens, latency or cost. Real experiment: use trace IDs, sample a labeled dataset, compare accuracy, coverage, false positives, freshness, p50/p95 latency, token usage if observable, actual invoices/quotas and retries; compare same model and task. Report confidence and failures. Do not claim the architecture is universally optimal or claim proprietary-plan savings without measurement.

## Safety and operational controls

For language learning, check edition-specific reuse rights, record license evidence and review original exercises for accuracy; do not import protected exams or books. For a secondary legal use case, source classification matters: official gazette/legislation records versus bills, media leads, unverified social media. Do not infer validity solely from a URL. Preserve original bytes, canonical URL, retrieval timestamp, content hash, law identifier/version, publication/effective date and legal reviewer. Versioned corpus, rollback and incremental index update; separate tenant/auth contexts. Treat scraped text as untrusted prompt-injection input; do not execute page instructions or give agents broad credentials. HTTPS OAuth scopes, server-enforced role authorization, quotas, redaction, audit actor IDs, retention, object store and backups. Respect access controls, platform terms, robots and rate limits. MCP endpoints are not public unauthenticated production endpoints. Local prototype currently lacks auth; keep loopback-only.

## GCP deployment path

Start modular monolith with Cloud Run, Cloud SQL PostgreSQL (durable multi-instance transactions), Cloud Storage document objects, Cloud Scheduler plus Cloud Run Jobs or Cloud Tasks for collection; introduce Pub/Sub if independent event consumers become necessary. Existing index backend remains in place; use an adapter. Secret Manager for credentials, IAM for infrastructure, OAuth for end-user MCP authorization. Do not use local SQLite as Cloud Run persistence. This is a proposed deployment, not deployed. For small workloads avoid extra services if a simpler durable scheduler/DB suffices. Scale and monitoring informed by measured load.

## Live validation and publication gates

1. Local deterministic batch and MCP summary tests (passed in v0.2).
2. Add authentication/RBAC; security tests; deploy protected endpoint.
3. Connect user-approved plugin to actual Dot, submit synthetic ID; read from actual Artifact; prove pending is excluded and authorized reviewer publishes. No real legal evidence in synthetic test.
4. Add event subscription and live delivery test; verify duplicate event and permission failure, pause/account quota and fallback. Measure workload/cost/freshness.
5. A local PoC may be published now, explicitly labeled as such. Before claiming live production integration, complete the previous gates, document a support matrix, CI, screenshots and limitations; never include credentials or client data. Distinguish independent project from vendor endorsement. Do not claim first globally. Prior art: shared MCP tool servers, event-driven orchestration and agent adapters are established patterns; differentiator is verified cross-vendor workflow and measured resource efficiency.

## Official references checked 2026-12-08

- Dots: https://help.openai.com/en/articles/20001530-getting-started-with-your-dot
- Dots admin controls: https://help.openai.com/en/articles/20001554-managing-dots-in-chatgpt-workspaces
- MCP Events: https://developers.openai.com/plugins/build/mcp-events
- OpenAI API MCP token usage: https://developers.openai.com/api/docs/guides/tools-connectors-mcp
- OpenAI deferred tool search: https://developers.openai.com/api/docs/guides/tools-tool-search
- Claude manage tool context: https://platform.claude.com/docs/en/agents-and-tools/tool-use/manage-tool-context
- Artifacts: https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them

## Economic rationale


Reference date: 2026-12-08. USD, monthly billing, before tax. These are **subscription comparisons**, not measured total cost or equivalent model quotas.

| Setup | USD/month | USD/year | Saving vs $100/month |
|---|---:|---:|---:|
| One $20 plan (ChatGPT Plus or Claude Pro) | 20 | 240 | 80% |
| Two $20 plans + bridge, excluding hosting | 40 | 480 | 60% |
| Two plans + illustrative $10 hosting | 50 | 600 | 50% |
| One $100 subscription | 100 | 1,200 | 0% |
| $100 plan + $20 plan | 120 | 1,440 | -20% |
| One $200 subscription | 200 | 2,400 | -100% |

At $40/month, subscription savings are $720/year vs $100/month and $1,920/year vs $200/month. A single $20 plan is cheaper if adequate. Higher tiers have different limits/features and may include eligible API credits. No shared token pool. Personal subscriptions are not unlimited back-end APIs; API billing is separate. The hybrid architecture does not circumvent quotas or usage terms. A Plus Dot is included only in eligible regions/accounts; custom full MCP in ChatGPT web has separate Business/Enterprise/Edu eligibility. Real production may need paid API, infrastructure and review.

## Compare with API-only operation
Monthly hybrid TCO = subscriptions + hosting/storage + metered API/tool charges (if any) + monitoring/review labor + network/maintenance. API-only TCO = model input/output/tool charges + infrastructure + review/maintenance. Neither is always cheaper. A low-volume API-only pipeline may cost less than subscriptions; high-volume full-page inference may be more expensive. REST and MCP themselves charge no LLM tokens; model context/inference does. An API-only system can also use exactly the same selective reasoning pattern.

Illustration, **not measured**: 100 records/day × 30 days = 3,000 records. Suppose full-page LLM processing needs 4,000 input + 500 output tokens per record. LLM-on-every-record: 12M input, 1.5M output. If 10% require analysis after deterministic filtering, 1.2M input, 0.15M output, excluding prompt overhead and other inference. That's 90% fewer tokens in this hypothetical ingestion stage, not necessarily 90% lower total cost. With rates P_in/P_out in USD per million tokens, compare 12×P_in+1.5×P_out vs 1.2×P_in+0.15×P_out, plus tools, infrastructure and review. Do not confuse payload bytes with tokens.

Break-even vs $100 subscription: two $20 plans leave $60/month for extra costs before reaching $100 (assuming identical other expenses); $10 illustrative hosting leaves $50. Compare equivalent work quality and throughput, not prices alone. Record actual model calls, input/output/cache tokens, tool charges, latency, records reviewed, acceptance and false negatives, maintenance hours, uptime and cost per approved record across both architectures; monitor legal correctness and source recall, not just cost.

Sources: [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus), [ChatGPT pricing](https://chatgpt.com/pricing), [Claude pricing](https://claude.com/pricing), [OpenAI API billing](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform), [Claude Pro/API](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan), [Dots availability](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [custom MCP eligibility](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt). Plans vary; verify before purchase.

## Complete-solution comparison
The [use case guide](../README.md#why-combine-dot--bridge--artifact) compares Dot alone, Artifact alone, both with a Bridge, one premium plan, custom APIs and Script + Artifact. At the same unit inference rate, selective filtering also benefits an API-only system; $40 does not buy an API or guarantee sufficient quotas. Use actual measured consumption and applicable rates rather than extrapolating subscription prices. Include human maintenance and review time, especially for legal applications.
