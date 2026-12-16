# Engineering log / Bitácora de ingeniería

Updated: 2026-12-13 (Argentina). Maintainer: César Riat — https://cesarriat.com.

This is a decision and evidence log, not a transcript or production-readiness claim. "Observed" means independently checked through a tool, database, or CI; "reported" means the owner supplied a runtime result from Dot or Claude/Claude Code. Live results refer to a controlled personal pilot. No credentials, private URLs, identities of learners, or real legal documents are included.

## Evolution / Evolución

| Stage | Problem and decision | Result and next boundary |
|---|---|---|
| v0.1–v0.2 | Separate research from specialized UI. Use a shared REST/MCP service, stable records and human review; do not send full scraped pages through a model. | Local prototype, then validation of nonempty fields. No vendor-to-vendor connection assumed. |
| v0.3 | Custom MCP availability was uncertain. Use a shared Google Doc as a diagnostic transport and then a structured Sheet. Separate portable data contract from storage. | Dot wrote a synthetic challenge and Artifact read it on refresh (owner-reported runtime, independent storage read). Initial link-editable tests used synthetic data only. |
| v0.4 | Link-editable storage was not suitable for production. Add restricted sharing, deterministic Apps Script validation, canonical SHA-256, publication sequence and human review. Package the reusable setup instructions and tests. | Restricted English Journey pilot: approved pack → Artifact summary → human approval → targeted follow-up pack (8 missed verbs, 2 new) → Artifact import. The runtime was reported by the owner; persistent data and challenge/hash/sequence checks verified the interchange. Retain this as a low-infrastructure alternative. |
| v0.5 local | Sheets requires too much manual work at scale. Add local REST batching, review policies, dashboard, SQLite and event-envelope primitives. | Local tests and synthetic bulk benchmark; not a distributed or autonomous production service. |
| v0.5 private tunnel, Dec 10–11 | Avoid paid hosting while validating custom MCP access. Create the OpenAI Secure MCP Tunnel, scope it to the authorized workspace, use a local diagnostic echo, then replace diagnostic tools with a synthetic SQLite MCP adapter. | Dot reported matching echo; ChatGPT independently tested it. Cached metadata initially produced JSON-RPC -32602; refreshing the complement fixed discovery. Server returned version 0.5-pilot, synthetic_only, human_review_required, events disabled. |
| v0.5 review + readback | Permit agents to propose and read only approved records. Keep approval local and separate. | Dot proposed fixture with challenge BRIDGE-7c41e9a0d35f2b86. Owner/Claude Code verified pending record, hash and DB integrity; ChatGPT pending read was denied. Owner approved explicitly, then Dot read back. Independent ChatGPT MCP read confirmed publication_seq=1 and matching full hash/ID. |
| v0.5 cross-vendor HTTP | The OpenAI private tunnel cannot be reused as Claude's remote MCP URL. Add a separate consumer-only Streamable HTTP adapter using the same synthetic SQLite store, authenticated by a temporary bearer secret, via temporary outbound HTTPS forwarding. | HTTP QA passed; CI run [48895570106](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48895570106) succeeded for [696ad77](https://github.com/cesarriat/dot-artifact-bridge/commit/696ad77acf78db6566f3f34be7d7c8b4e567acfa). Owner reported Claude chat read seq=1 with matching challenge/ID, 401 for absent/false credentials, 404 for review route, four tools, one shared DB and no changes. ChatGPT independently re-read seq=1 on Dec 11. At this checkpoint the Artifact runtime had not yet been tested. |
| v0.5 actual Artifact runtime | Distinguish chat calls from runtime calls; import publication 1 and submit fixed feedback only through the Artifact's explicit user action, not intermediary chat. | Owner/Claude Code reported six new HTTP calls (11 → 17), zero intervening Claude chat and OpenAI tunnel calls, synthetic session_summary ID prefix 613faa84 matching an independently computed copy, pending with no reviewer/sequence and one publication only; SQLite integrity OK. ChatGPT separately observed only publication 1. That feedback was pending at this checkpoint. |
| v0.5 closed bidirectional MCP loop | Human reviews only the pending synthetic feedback; the Dot retrieves it from the shared MCP backend. | Owner/Claude Code reported explicit local review, two publications/no pending, DB integrity OK. Dot reported successful list/get. ChatGPT independently called both real MCP tools and verified exactly the matching record at seq 2. No need to rerun the pilot to establish this result. |

## Dec 11 cross-vendor checkpoint

Synthetic record: `a676eb3d81c3893f6402a8538254c4bb6a33b683b503b2efe469d9727aa4d4b0`. This is a generated test record, not personal data.

- Dot → OpenAI tunnel → SQLite → human local approval → Dot readback: observed/reported evidence as above.
- Claude chat → authenticated HTTPS adapter → same approved record: owner-reported, including local verification. This is **not** proof of an Artifact calling that connector.
- No Google Sheet participated in this MCP test. No separate metered inference API was required; subscription limits, tunnel access requirements and future hosting costs still apply.
- Tool access and authentication are separate from data review. There is no remote approval tool. Stop the temporary consumer tunnel and revoke the test secret after testing.
- Actual Artifact runtime checkpoint (reported Dec 11, Argentina): reads seq 1 through custom MCP and sends fixed fictional feedback (0/1, missed verb follow up). Counters 11 → 17; no intervening chat or Dot calls. SQLite inspection reported pending record 613faa84…, no reviewer/sequence and integrity OK. ChatGPT independently read the approved list and only seq 1 was visible. No personal data.
- Final checkpoint (Dec 11, Argentina / Dec 12 UTC): owner/Claude Code reported local human approval, two publications, no pending records and integrity OK. Dot reported successful readback. Independent ChatGPT MCP list_demo_publications(after=1) and get_demo_record returned the same record: publication_seq 2, kind session_summary, pack_id a676eb3d81c3893f6402a8538254c4bb6a33b683b503b2efe469d9727aa4d4b0, missed_verbs [follow up], correct 0, total 1, id/content_hash 613faa84acc2bf2f0ba9c1c390a4615a805ae1b6d9e846b525f982b5df681a59. The private MCP round trip is closed; no further execution is required to prove this checkpoint.
- Next distinct milestone: real MCP Events subscription and delivery; then stable OAuth service and publication. Do not confuse a manually triggered Dot read with an autonomous event.

## Why these changes matter (ES)

1. **Doc → Sheets:** primero demostramos que dos productos podían intercambiar información sin integración nativa; luego pasamos de un recibo a un contrato estructurado.
2. **Sheets restringido + validador:** evitamos que un agente apruebe sus propuestas, hicimos reproducibles los hashes y cerramos el ciclo adaptativo de inglés. Conservamos esta opción económica, no la presentamos como backend masivo.
3. **MCP/REST + SQLite:** retiramos la hoja del camino crítico. El servicio determinista valida y publica; el modelo investiga o enseña. La aprobación humana sigue separada.
4. **Túnel privado:** probamos el complemento de OpenAI con acceso acotado y sin levantar un servidor productivo. El error de descubrimiento se resolvió actualizando las herramientas del complemento, no desactivando controles.
5. **HTTP para Claude:** reutilizamos el almacenamiento y el contrato, no el túnel específico de OpenAI. La prueba con Claude chat se reportó exitosa; el runtime privado de Artifact y la escritura del feedback sintético pendiente también se reportaron exitosos con evidencia del servidor. Se completó la aprobación humana local y lectura por Dot; ChatGPT verificó independientemente el registro 2 (list/get).
6. **Distribución:** no convertir la notebook ni el túnel temporal en un servicio público. Un endpoint estable con OAuth por usuario, aislamiento y dos paquetes instalables es el próximo objetivo. [Roadmap de distribución](DISTRIBUTION.md).

## Reproducibility and change control

- [v0.4 refactor PR](https://github.com/cesarriat/dot-artifact-bridge/pull/2): preserve verified Sheets path.
- [v0.5 pilot MCP implementation](https://github.com/cesarriat/dot-artifact-bridge/commit/8662f489fbb71f3e49493287989e9b3e2cad144f).
- [Cross-vendor setup and acceptance](CROSS-VENDOR-PILOT.md); [earlier evidence](EVIDENCE.md).
- Every subsequent update should record date, hypothesis, change, affected commit, verification path, failures and unresolved limitations. Never publish secrets, private endpoints or raw user data.
- Git pushes update version-controlled source; CI tests it. Deployment changes a running service. The local pilot was deployed to the owner's machine by Claude Code. Public hosting and marketplace listings are not deployed by these Git commits.

## 2026-12-11 — v0.6 event delivery experiment (offline)

- Hypothesis: a real event notification can remove repeated manual polling, without changing the proven bidirectional MCP or adaptive Sheets pilots.
- Change: independent loopback HTTP MCP pilot and SQLite subscription/outbox, signed challenge verification, retry and unsubscribe. No remote emit/approval, no existing database access. Exact callback host allowlist, public IP validation and TLS pinning. Local operator emits only an unpredictable synthetic challenge after a subscription.
- Evidence: 6/6 isolated unittest cases passed; HTTP requests exercised with Starlette TestClient; callback transport injected locally. No real OpenAI callback received or Dot event observed. No cloud or inference API deployed.
- Next: run behind owner-scoped private HTTP tunnel, rescan plugin, register subscription, emit once, confirm matching notification without prompting, unsubscribe. If private tunnel cannot forward events, record the blocker. See [event pilot](EVENT-PILOT.md). Public OAuth service and directory distribution remain future work.

## 2026-12-12 — live event discovery verified; task subscription blocked

- Owner's local Claude Code report: private HTTP tunnel healthy, v0.6 served, six tests passed (Windows SQLite strict cleanup issue noted separately), previous v0.5 DB preserved. Callback allowlist initially empty intentionally.
- First Dot request: event not available in its trigger metadata, 0 active subscriptions. ChatGPT then refreshed the already installed custom plugin via Settings > Plugins > Refresh tools; the UI confirmed `Tools refreshed`. Its live details explicitly displayed `Events` > `bridge.pilot.ready` and only `server_info`. Discovery is now verified in the real ChatGPT account.
- ChatGPT sent one fresh subscription request in the owner's Bridge Research Dot after discovery. Dot UI showed the subscription action in progress, then Dot reported the task service error `Unable to complete task request. Try again.` / `The task service returned an unexpected error.` Dot reported zero active subscriptions and no task created. This is distinct from the prior missing-metadata failure; no successful subscription or webhook proven.
- Next: inspect local server/tunnel request metadata for the time of the attempt, without logging callback credentials, full URLs or tokens. Determine whether `events/subscribe` reached the local server and what JSON-RPC response was returned. Only if the actual OpenAI callback hostname is verified should the existing allowlist be updated; do not weaken it. If no subscribe request reached the server, investigate the task-service/workspace/tunnel event path rather than repeating earlier pilots.

## 2026-12-12 — live subscription established

- Owner's local Claude Code report identified the earlier task-service error as the pilot's intentional `destination_not_allowed` rejection. The observed callback hostname was verified by the operator and added as an exact host, without wildcards; tunnel stayed ready. No callback URL, secret or account identifiers published.
- Bridge Research subsequently reported successful subscription to `bridge.pilot.ready`. Independently verified via ChatGPT's actual MCP `server_info` call: `version=0.6-event-pilot`, `synthetic_only=true`, `events_enabled=true`, `active_subscriptions=1`, `events=0`, `deliveries=[]`.
- Next validation: emit one fresh unpredictable synthetic challenge locally, without revealing it to Dot or prompting Dot after emission. Observe signed delivery receipt and independent autonomous Dot notification matching event ID and challenge. Real autonomous delivery remains unverified until both are observed.

## 2026-12-11 22:19–22:20 Argentina (2026-12-12 UTC) — real autonomous Dot event pilot succeeded

- Local operator emitted one fresh synthetic challenge after confirming one active subscription and zero events. Owner's local Claude Code report: emitted at 22:19:57 ART; HTTPS callback returned a 2xx (exact code not retained); accepted on attempt 1. No polling or follow-up prompt.
- Owner-provided screenshot shows Bridge Research's spontaneous notification: `BRIDGE-EVENT-3b249ca426894fa681607002` and `evt_52ddcb74d5e4d5933cfd9a3eee271027b76229a6490f9b8a5444402448cc09d2`, with task activity reporting the first real event received and notified without polling at 22:20 ART.
- Independently checked the actual MCP `server_info` after the screenshot: `events=1`, `active_subscriptions=1`, matching `event_id`, `attempts=1`, `accepted=true`. Recomputed SHA-256 of UTF-8 challenge with Python stdlib: `evt_` + digest exactly matches the event ID. The challenge is a spent synthetic fixture, not a credential.
- **PASS: private v0.6 event discovery, subscription, signed webhook acceptance and autonomous Dot notification.** The previous bidirectional MCP and Sheets pilots remain separate, intact evidence. No full automatic Artifact-to-Dot production workflow, autonomous Claude Artifact wake-up, real unsubscribe, long-running renewal, multi-tenant/OAuth production deployment, or directory approval is claimed. Next: integrate approved-publication events with the real Bridge using a transactional outbox; then address stable public hosting, permissions, installation and distribution. Do not repeat the completed test.

## 2026-12-12 — original screenshot archived

- The maintainer's actual WebP screenshot of the autonomous notification is now preserved in Git: [live screenshot](../assets/evidence/dot-mcp-event-live-2026-12-11.webp). It contains the spent synthetic challenge and event ID and task activity, not credentials or private endpoints. SHA-256 of the original image: `bf9488ab28b5dbce5a52a18082ff0950cb525d6d88f19731cca7244686043f04`.
- Updated the distribution roadmap to mark the event-transport milestone complete; approval-triggered delivery and public onboarding remain distinct work. Do not repeat completed transport tests.

## 2026-12-12 — v0.7 alpha / Integración local

The operator reported shutdown of both temporary services, removal of temporary consumer access and retention of private evidence. No tunnels were restarted. See [the new guide](PUBLICATION-PILOT.md) for the callback verification history and portable Windows commands.

The synthetic reviewer now writes an approved summary and queues its metadata atomically. A forced outbox error rolled back approval. Rejection, project filtering, cancellation, duplicate review, restart and stable retry identity passed locally with an injected receiver. Python 3.12 ran 38 unittest cases plus three standalone test functions with temporary directories. Node passed eight hash vectors, nine adapter checks and the mock Sheet workflow. Live combined delivery and public deployment remain open.

[GitHub Actions run 48970080183](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48970080183) on code commit 2646f3d passed on Windows and Ubuntu. Each runner reported 41 tests and 5 subtests passed, 2 warnings, and all Node checks passed. Windows also executed the launcher status action against a fresh empty test database. Other batch actions and real delivery are outside this CI result.

## 2026-12-12 — v0.8 alpha / Espacios de trabajo

[CI for 9cd52bc](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48970870728) passed. The Windows and Ubuntu jobs run the existing suite. Six additional tests run in the dedicated PostgreSQL 16 job using generated RSA credentials and a disposable database. They cover token rejection, authorization, tenant isolation for identical record IDs, concurrent review, revocation, rejection and transactional rollback. The intentional outbox permission error verifies that a failed event insert leaves the proposal pending without a gap in publication order. Chrome exercised the review panel at 390 and 1150 pixels with requests routed to the ASGI test client. The dedicated Docker image built successfully.

No live identity provider, public endpoint, marketplace submission or PostgreSQL webhook delivery was exercised. No pilot was restarted. See [operator instructions and limitations](WORKSPACES.md).

## 2026-12-12 — v0.9 alpha / Espacios conectados

[CI 48971943759](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48971943759) on code 394d0cf passed. Windows and Ubuntu each passed 41 tests and five subtests, with two warnings. The nine tests skipped there passed separately in the PostgreSQL job with one warning. Node passed eight vectors and nine adapter checks. The image built and Compose configuration validated without starting a deployment.

The MCP Python client initialized and read the scoped tool list. An independent synthetic RPC test covered proposal, review, subscription, failed delivery and retry with identical ID, approved lookup, repeated cancellation and cascading revocation. Chrome rejected an invalid OAuth state and completed PKCE against an injected test issuer. The HTTP callback was simulated. No external identity account, tunnel, cloud or marketplace was activated. [Deployment notes and remaining gates](CONNECTED.md).

## 2026-12-13 — Local onboarding first / Propuesta inicial, postergada

**Decisión de diseño.** Priorizamos una miniweb local para reducir los pasos manuales sin centralizar credenciales de terceros. GitHub distribuye el paquete. Cada persona autoriza sus conexiones. El alojamiento continuo queda como opción. La guía de instalación en un Artifact se reserva para entornos sin instalación permitida y con autorización de la organización.

**Evidence boundary.** [Roadmap](DISTRIBUTION.md) updated. No installer shipped, infrastructure provisioned or live tests repeated. The next integration test must link human approval to an automatic notification in the same live run.

## 2026-12-13 — Orden corregido / Revised priorities

Primero la Skill existente, después MCP y luego el plugin. Evaluar la miniweb únicamente si persiste una dificultad concreta. Reutilizar la evidencia anterior y verificar solo el cambio pendiente de cada paso. [Plan vigente](DISTRIBUTION.md).

## 2026-12-13 — Bridge onboarding · Revisión de instrucciones

La [guía](../distribution/skills/bridge-onboarding/SKILL.md) ahora distingue consulta de estado, lectura y escritura, conserva el punto de reanudación y evita generar desafíos al revisar avances. La versión 0.9 usa `get_publication` con `id`. Los pilotos 0.5 y 0.7 usan `get_demo_record` con `record_id`. El piloto 0.6 se limita a eventos.

Static checks against source at `5e61ece` covered frontmatter, v0.5 tools, consumer restrictions, event names, v0.7 tools, workspace tools, ID arguments and exercise fields. No live calls, installation or directory submission. Observe the next requested operation in its actual client instead of replaying previous pilots.

## 2026-12-13 — Private MCP target / Prueba pendiente

Elegimos SQLite v0.7 para aislar la pregunta pendiente. ¿La aprobación de un resumen activa al Dot sin un pedido posterior? Reservamos PostgreSQL para el despliegue alojado. La [guía](PUBLICATION-PILOT.md) permite retomar un resumen pendiente. El comando local `approve-notify` exige una sola entrega en cola dentro de la transacción. La aprobación sin conexión sigue disponible.

Local validation used temporary data and simulated delivery. The tests cover expired and multiple subscriptions, rollback, retry with the same pending ID and cancellation with URL-only delivery. Explicit invalid modes are rejected. No live provider delivery, public release or credential change was performed.

## 2026-12-13 — Bridge Onboarding 0.1.0 · distribución desde GitHub

Los dos catálogos del repositorio apuntan a la misma Skill. Los paquetes de [instalación](INSTALL.md) se generan con `python scripts/package_onboarding.py`. Para comprobar que coinciden con la fuente, ejecutar `python scripts/package_onboarding.py --check`.

Confirmed local marketplace discovery, installation and enabled status using Codex CLI 0.172.0-alpha.2 with an isolated profile. The installed instructions matched the source byte for byte. No Claude Code installation, hosted directory submission, user account changes or live MCP delivery were tested. The private approval-triggered notification remains an independent check.

## 2026-12-13 — Bridge Local 0.2.0 · Instalación asistida

[Bridge Local](INSTALL.md) complementa el catálogo de orientación. El instalador crea un entorno virtual, genera un catálogo con rutas locales y prueba el servidor sintético por stdio. Los adaptadores opcionales comparten la base del nuevo entorno. El instalador no inicia servicios de red ni cambia credenciales.

Tested the extracted archive with Python 3.12 and isolated Codex CLI on Linux. Installed via an offline wheelhouse built from the available environment. The MCP probe checked server_info and the exact tool set. Codex app-server independently listed all five tools from the installed plugin. Rerunning setup reused the installation. Package checks and refusal to replace unrelated directories passed. Windows, online dependency resolution, Claude Code, cloud account authorization and live approval-triggered delivery remain unverified.

## 2026-12-16 — v0.7 · English Journey

El operador reportó una prueba privada con datos sintéticos. Al aprobar el resumen, el Bridge emitió un evento y el Dot informó el ID del evento, el registro y la secuencia 2 sin otro pedido. El [informe del piloto](PUBLICATION-PILOT.md) registra la primera entrega, el vencimiento y recuperación de la suscripción y la recarga del conector. La prueba responde la pregunta del 13 de diciembre. Quedan pendientes el cierre seguro, los permisos mínimos y la recuperación sostenida.

## Cierre del piloto privado v0.7

El operador informó que revocó la credencial administrativa y eliminó el conector. Los registros de cierre indican que el servidor y los túneles se detuvieron. Se conservaron las bases y la evidencia. El [informe de cierre](PUBLICATION-PILOT.md) detalla el alcance y los controles pendientes. No hace falta emitir otro evento para verificar el cierre.
