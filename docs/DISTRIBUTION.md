# Distribution roadmap / Roadmap de distribución

2026-12-11 (Argentina) — design, updated with the closed private bidirectional MCP checkpoint and verified live v0.6 autonomous event pilot; not a deployed public service. The v0.4 private-Sheets kit and v0.5 synthetic MCP pilot remain distinct.

## One service, two installation surfaces

```mermaid
flowchart LR
  D["ChatGPT / Dot"] <-->|MCP + OAuth| B["Bridge: shared API, policy, storage"]
  A["Claude / Artifact"] <-->|MCP + OAuth| B
  W["Deterministic worker"] -->|REST batches| B
  B <-->|review queue| H["Human / authorized reviewer"]
  B -->|signed event, authorized subscription| D
  B --> P["PostgreSQL + durable outbox (planned)"]
```

A skill is portable workflow guidance, not a server or a permission grant. MCP exposes typed capabilities. REST handles bulk deterministic work. A plugin is a distribution bundle of skills and/or MCP configuration. An Artifact is an application interface; its access to a custom connector must be tested in that runtime. The private synthetic runtime read/write was reported successful with server-side evidence; production compatibility still needs validation. A public directory listing is not permission to read anybody's data.

## Recommended product flow (ES)

1. El usuario abre una página de inicio del Bridge con dos botones de instalación (uno por proveedor) y opción self-hosted.
2. Instala el complemento de ChatGPT; inicia sesión mediante OAuth en el Bridge y autoriza únicamente los scopes necesarios.
3. Instala el plugin/conector de Claude y vincula la misma cuenta del Bridge, con scopes de consumidor. No comparte contraseñas de un proveedor con el otro.
4. Elige/provisiona un proyecto privado (English Journey, Outfit, Arandu, u otro) y el rol. La skill guía la inicialización, comprueba permisos, valida el contrato y realiza un ensayo sintético.
5. El Dot propone datos o reacciona a eventos autorizados; la aplicación consulta publicaciones y, cuando corresponda, propone feedback. La revisión se realiza desde una UI mínima, individual o por lote, con auditoría. Nunca se autoaprueba un agente.
6. El Bridge gestiona secuencias y estados. La programación no depende de que la notebook ni una hoja estén abiertas. El Artifact consulta al abrir/refrescar; no asumir que una página cerrada ejecuta código. El backend puede hacer tareas deterministas mientras está cerrado.

A single landing link can guide both installations, but it cannot silently install software, grant account permissions, or connect two ecosystems. Keep consent explicit and test the experience with fresh user accounts. The UI should surface unsupported plans/runtimes, connection failures, revocation and status.

## OpenAI: public plugin

- Package the shared skill, a stable remote Streamable HTTP MCP URL, metadata, and icon in the supported plugin ZIP format. OpenAI supports skills + MCP and an onboarding skill.
- Use OAuth 2.1 with per-user identity, least-privilege scopes, HTTPS discovery and supported client registration. A fixed bearer token/API key is **not** supported for public remote plugin submissions. The private Secure MCP Tunnel is for development and does not meet the public endpoint requirement.
- Verify publisher identity and domain, upload, connect/scan tools, resolve findings, submit for review and publish only after acceptance. OpenAI supports one connected server per plugin. No secret in ZIP or Git.
- MCP Events: implement real HTTP event discovery/list/subscribe/unsubscribe, callback verification, signed webhooks, scoped persistent subscriptions, durable outbox, retries and SSRF safeguards. Test an actual Dot subscription and delivery, not only a locally signed envelope.
- Official: [package](https://developers.openai.com/plugins/build/plugins), [submission](https://developers.openai.com/plugins/deploy/submission), [remote requirements](https://developers.openai.com/plugins/deploy/app-review), [authentication](https://developers.openai.com/plugins/build/auth), [events](https://developers.openai.com/plugins/build/mcp-events).

## Anthropic: public connector + plugin bundle

- The current Claude developer portal accepts submissions from paid plans including Pro. Use [claude.ai/directory/manage](https://claude.ai/directory/manage). Submit the remote MCP server as a connector and a plugin bundle with the common workflow skill referencing the same endpoint; pair the listings from the same publisher.
- The connector is the backend access path; the skill teaches a repeatable workflow. Use the same Bridge API and identity, not a duplicate store. The connector and skill can also be installed privately while developing.
- A GitHub-hosted Claude Code marketplace is a separate developer distribution route; it is not the official Claude directory, and a Claude Code install does not establish that an Artifact can use a connector.
- The private diagnostic Artifact runtime read/write has been reported successful. Validate the production setup in each supported runtime before promising general Artifact support. No hardcoded fallback data or tokens inside the app. Preserve Sheets as a personal fallback.
- Official: [directory publishing](https://claude.com/docs/directory/publish), [custom connector](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), [Claude Code marketplace](https://code.claude.com/docs/en/plugins/create-marketplace).

## Deployment gates

| Gate | Required result | Status |
|---|---|---|
| Private synthetic MCP | Dot submission/read; Claude chat read from shared DB | Observed/reported; see engineering log |
| Artifact feedback | Runtime custom connector import + synthetic feedback + independent readback | Closed: owner-reported runtime and human approval; Dot readback reported and ChatGPT independently confirmed the matching seq 2 record via MCP list/get |
| Private event transport | Real subscription, signed webhook accepted on first attempt and autonomous Dot notification | **Passed** — [live evidence](EVENT-PILOT.md) | 
| Publication-trigger integration | A newly approved summary atomically creates a durable event; authorized Dot receives it without manual emission | Pending — no repeat of the v0.5/v0.6 transport tests |
| Stable service | Container, TLS, OAuth, scoped tools/project membership, separated reviewer permissions, per-tenant DB isolation, pagination/limits, quotas, logging without secrets, backups/deletion and security tests | Pending |
| Usable setup | One landing page, two install/connect flows, explicit consent, self-test and clear approval queue | Designed |
| Publisher review | Stable public endpoint, metadata, privacy policy/support, compliant manifests and platform review | Pending |

Recommended first deployment: a small always-on container service plus managed PostgreSQL and a durable job/event worker, using a managed OAuth provider rather than inventing authentication. Any authorized cloud or self-hosted equivalent can work. The same contract and service code should run independently of provider. Hosting, connectivity, and usage costs must be measured; neither personal subscription is an unlimited inference API. For users without infrastructure, retain the Sheets path. For developers needing control, provide a documented self-hosted installation.

Production safety: choose OAuth principals/roles on the server; never trust a claimed role or project ID from the model. Require explicit user action for approvals and sensitive writes. A routine low-risk event may trigger a deterministic batch; it may not bypass review rules. Treat all web data, feedback and tool output as untrusted data, not instructions. Scope and bound events; no large payloads or credentials. Public code does not imply public data.

## Draft reusable onboarding skill

[SKILL.md](../distribution/skills/bridge-onboarding/SKILL.md) provides provider-neutral setup guidance. This is source for the future bundles, **not a submitted/approved marketplace package**. Do not bundle the temporary URL or bearer secret. Generate platform manifests only when a real stable authenticated endpoint and verified publisher are available.

## Publication / communication

Describe the project as an independent open-source interoperability framework. Do not use the logo or product names to imply endorsement. The public source, decision log, evidence, reproducible tests and eventual installation links are distinct from production deployment. Give both providers honest capability boundaries. Support: https://cesarriat.com.

## Next session — December 12 (Argentina)

- [x] Private bidirectional MCP synthetic loop closed: no need to repeat it.
- [ ] End the temporary Claude HTTPS forwarding and revoke its demo credential; preserve the SQLite database and code. Keep the OpenAI tunnel only if needed for a separate authorized test.
- [x] Isolated MCP Events pilot: real subscription, signed webhook accepted and autonomous Dot reaction observed. [Live evidence and screenshot](EVENT-PILOT.md). No repeat needed.
- [ ] Connect the existing publication workflow to an outbox in the same transaction, use scoped subscriptions and emit only approved summary metadata, not raw payloads. Test this new integration locally, then validate a single publication-triggered notification end to end. This is not another isolated event test.
- [ ] Design production HTTPS + OAuth architecture, tenant/project isolation, minimum scopes, durable data, review/audit, secrets and cost limits. No paid resources or public service without owner authorization.
- [ ] Prepare platform-specific install packages and one onboarding landing page. Submit to directories only after review and a stable authenticated service.

The completed Sheets and private MCP checkpoints are historical evidence, not tasks to redo. Future regression tests may use separate synthetic IDs only when they serve a new acceptance criterion.
