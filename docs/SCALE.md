# From the verified pilot to a scalable Bridge / Del piloto a escala

**v0.5 development branch, not a production deployment.** v0.4 validated real cross-provider feedback through restricted Sheets. Sheets remains an optional bootstrap, not the default production transport.

## What is implemented in this branch
- Opt-in local policy worker: dry-run by default, deterministic structural checks, 100-record atomic pages, keyset cursor, no approval by the submitter, exception retention. Only original-claimed English Journey test packs and valid feedback are eligible; legal data never qualifies. An original-claimed item is not verified copyright clearance or pedagogical quality.
- Read-only localhost dashboard at /dashboard: actual counts, approximate structural eligibility preview and exception reasons for first 100 pending English records. Not an authenticated admin console.
- Run the worker using the same local database as the existing REST/MCP server. No Sheets or LLM is needed for these deterministic operations.

```bash
python -m pip install -e '.[test]'
BRIDGE_V03_DB=bridge-test.sqlite3 python -m uvicorn dot_artifact_bridge.service:app --host 127.0.0.1 --port 8000
# separate terminal, with synthetic data only
python -m dot_artifact_bridge.automation --db bridge-test.sqlite3 --pages 10
# explicit operator opt-in:
python -m dot_artifact_bridge.automation --db bridge-test.sqlite3 --pages 10 --apply
```

A cron or platform scheduler can execute the command periodically; no scheduled job or cloud service was installed. The preview is informational and the worker revalidates under a transaction. The local server and dashboard remain unauthenticated, localhost only. Do not expose via tunnel or public ingress.

Observed local smoke benchmark: 1,000 distinct synthetic packs, batches of 100; 0.075 s ingestion, 0.076 s policy publication, 1,000 approved in a temporary SQLite database in a single process. Not replicated, not a load test of Postgres, network, concurrent clients, models, inference cost or sustained throughput. 22 unittest tests passed in the local environment; 8 hash vectors and 9 adapter checks also passed. All timings are illustrative machine-specific measurements.

## Target architecture (not implemented yet)

- GCP reference deployment: Cloud Run REST/MCP service, Cloud SQL PostgreSQL, Cloud Tasks for retryable jobs, Cloud Scheduler for fixed cadences, Secret Manager and service accounts. For very small workloads a single managed PostgreSQL and a worker may suffice. No subscription bypass; separately provision cloud billing.
- One durable store for candidates, approved publications, policies, runs, job leases and outbox events. Composite indexes on tenant/project/status/cursor. Tenant and role are derived from authenticated credentials, never from untrusted payloads. A transaction commits both publication and outbox; a worker delivers at least once, using idempotency keys, exponential retry and dead-letter queues. PostgreSQL workers use row-level claims with SKIP LOCKED and lease expiry. Cursor advances on committed publication, not ingest time; enforce ordering under concurrency.
- Auth: OAuth for human/agent MCP connections; scoped workload identity or credentials for REST; producer, consumer, reviewer and platform worker roles; enforce project-level authorization, TLS, quotas, audit, revocation. Actor labels and hashes are not authentication. Secrets never embedded in Artifacts.
- MCP tools should be bounded and usable without the model reading all rows: propose, fetch approved delta/full record, submit feedback, claim bounded job. REST for batches, bulk ingestion, exports and deterministic workers; one validation service and contract.
- Jobs: stable source changes (REST, feeds or permitted crawling) are deduplicated before model calls; use agents only for semantic work or exceptions. Workers do not assume access to consumer subscription inference APIs. For reliable large-scale inference use authorized metered APIs or own models with measured costs and quotas.
- Events: a published feedback or content-ready notification contains project, record ID and cursor, no raw sensitive content. OpenAI documents MCP Events for dots; implement authenticated subscription storage, signed delivery, callback verification, expiry and retries per current spec. Actual custom MCP connection and event-triggered Dot invocation remain untested. Claude Artifact pulls approved deltas on open/refresh using an authorized connector; do not assume it runs when closed. A hosted app can use SSE or polling while open.
- UX: one project setup, status dashboard, exceptions queue with evidence, approve/reject selection in bulk, rule editor with explicit policy consent and audit, pause/retry controls, activity/error history. Routine approved-policy records should not require a click. Human review remains for high-risk changes, uncertain provenance, policy drift and disputed quality.

## Delivery stages & exit gates
| Stage | Deliverables | Exit gate |
|---|---|---|
| v0.4 baseline | Merge/release validated Sheets pilot | CI green, author approves release |
| v0.5 local slice | Policy worker + operational dashboard | Dry-run, opt-in, exception and feedback tests |
| v0.5 hosted prototype | Postgres, job/outbox, OAuth, project isolation, dashboard actions, cloud deploy | Concurrent worker/retry/idempotency tests; no cross-project access; authenticated vendor tool calls |
| v0.6 automation | Dot schedules/events, real Artifact read/write, latency and load observations | Fresh challenge, no manual transfer, deduplicated event, independent readback, kill switch |
| Production | Observability, cost and SLO budgets, backups, tenant controls | Security review, load test and measured cost per successful operation |

Official references: [OpenAI MCP Events](https://developers.openai.com/plugins/build/mcp-events), [custom MCP setup](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt), [Dot recurring work](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot). Account eligibility and user authorization must be tested, not inferred from documentation.

## Español — qué cambia
Google Sheets fue un experimento de interoperabilidad; no es la infraestructura para miles de operaciones. La siguiente versión separa transporte, políticas y ejecución. El worker local puede publicar lotes elegibles sin una aprobación por fila, después de habilitar explícitamente una política; el panel muestra excepciones. Todavía falta el servicio alojado autenticado, PostgreSQL, cola durable, eventos, interfaz de revisión masiva y verificar Dot/Artifact contra el MCP propio. La autonomía no se presenta como probada hasta observar una corrida real disparada sin intervención. Para datos legales reales, no se automatiza la aprobación sustantiva.
