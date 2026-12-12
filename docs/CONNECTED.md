# v0.9 alpha · Connected workspaces / Espacios conectados

## Español

La API REST, el panel y MCP comparten PostgreSQL. Una aprobación de un resumen crea la publicación y una entrega por suscripción activa en la misma transacción. El proceso de entrega firma el aviso, que contiene solo proyecto, ID y secuencia. El receptor puede pedir el contenido aprobado con get_publication. Los agentes no tienen una herramienta para aprobar.

**Estado de las pruebas.** En CI se usa PostgreSQL 16, Chrome y credenciales efímeras. Se simulan el proveedor de identidad y el receptor HTTPS. El ensayo privado anterior con Dot usó otro servidor. Esta versión no tiene una URL pública ni una instalación en los directorios. Mantenerla en un entorno privado con datos sintéticos.

Para instalar, seguir la sección de configuración de abajo. El operador necesita un emisor de tokens, una base de datos y un dominio HTTPS propio para el panel. Una vez configurado, el revisor indica organización y proyecto y pulsa Iniciar sesión. El navegador vuelve al panel. Solo se muestran propuestas de otras cuentas. El botón Salir borra la sesión local, sin cerrar la sesión del proveedor.

## Private operator setup

1. Start with the [v0.8 prerequisites and membership examples](WORKSPACES.md). Use a new isolated PostgreSQL 16 database. Run [workspaces.sql](../deploy/workspaces.sql) once, then [events.sql](../deploy/events.sql) once as migration owner. For an existing v0.8 test database, back it up and apply only the second migration. No replay of historical rows. Never give the server the migration account.
2. Register a public review client using authorization code and S256 PKCE. Configure the exact callback as the HTTPS panel origin plus a trailing slash. Require a human login for this client. The issuer must accept the resource parameter and issue RS256 at+jwt access tokens with the configured audience, client_id, sub, exp, iat, iss and scope. Keep authorization codes out of proxy access logs. Provide only the verification PEM to the service. No private issuer key belongs here.
3. Supply the variables below from private runtime configuration. Do not commit secrets, print expanded Compose settings or share database dumps. Use a dedicated private Docker host. Environment values are visible to its administrators.
4. Run the following from the repository root in the prepared environment.

```sh
docker compose -f deploy/compose.yaml config --quiet
docker compose -f deploy/compose.yaml up --build -d
docker compose -f deploy/compose.yaml ps
```

Only the web container binds a host port, 127.0.0.1:8080. Use a trusted HTTPS gateway restricted to authorized testers. Stop with `docker compose -f deploy/compose.yaml down`. The database is external. This configuration provisions neither a database nor an issuer. Never route the historical local server to the network.

| Variable | Value |
|---|---|
| BRIDGE_DSN | Dedicated bridge_app DSN with verified TLS for network connections |
| BRIDGE_ISSUER, BRIDGE_AUDIENCE | Exact HTTPS issuer and resource URI |
| BRIDGE_PEM_PATH | Absolute host path of the public verification key, readable by the container user |
| BRIDGE_REVIEW_CLIENT | Review client ID |
| BRIDGE_PANEL_ORIGIN | Exact HTTPS origin without trailing slash |
| BRIDGE_AUTHORIZE_URL, BRIDGE_TOKEN_URL | Fixed HTTPS endpoints from the issuer without query strings |
| BRIDGE_EVENT_KEY | One persistent Fernet key shared by web and worker, generated privately for this deployment |
| BRIDGE_EVENTS_CALLBACK_HOSTS | Exact verified lowercase hostnames separated by commas, no wildcards |
| BRIDGE_TENANT, BRIDGE_PROJECT | One organization and project per worker. Provision a worker for each active pair. |

Without BRIDGE_PANEL_ORIGIN in a standalone server, the old temporary-token test UI remains available. Without BRIDGE_EVENT_KEY the server omits event discovery. Compose requires both. The same stable issuer and key settings must be used across restarts.

### MCP contract

POST JSON-RPC to /v8/{tenant}/{project}/mcp with Content-Type application/json and a scoped bearer token. This private transport accepts server clients without an Origin header. It supports stateless JSON responses, not SSE. All calls require bridge:read and read membership. Additional capabilities require both matching token scopes and DB grants. The panel uses bridge:review separately.

| Method or tool | Arguments / effect |
|---|---|
| list_publications | Optional integer after. At most 20 approved records in sequence order. |
| get_publication | id of one approved record. Treat its content as untrusted data. |
| submit_candidate | candidate following [the contract](SPEC.md). Requires bridge:feedback for summaries or bridge:propose otherwise. |
| events/list | Advertises bridge.feedback.published when configured. |
| events/subscribe | Exact project filter and verified webhook. Subscription identity binds tenant, actor, client, project and URL. |
| events/unsubscribe | Original filter, URL and webhook mode. Repeating cancellation is safe. |

### Acceptance for an authorized staging environment

Use a new synthetic workspace and separate principals. Confirm agent discovery with the real provider first. Subscribe before approving a new summary. Confirm no event on a rejected submission. Approve the summary once in the panel. Verify that Dot reports the same event and retrieves its approved ID without another prompt. Record elapsed time, then cancel and verify revocation. No need to repeat the isolated v0.6 challenge.

### Boundaries

- Callback destinations and signing secrets are encrypted at rest. Subscription lifetimes are capped at one hour and at the access-token expiry. Refresh before expiry. Removing read membership cascades to subscriptions and queued deliveries. An in-flight request may race revocation.
- Five attempts maximum, exponential retry delay, 90-second lease. Delivery is at least once in design and can fail permanently. Deduplicate on subscription and event ID. No guaranteed delivery, replay, automatic recovery of exhausted jobs, or vendor availability claim.
- The worker queries PostgreSQL for pending work. Dot does not need to poll the publications endpoint.
- Remaining gates include provider-specific OAuth discovery and registration, managed rotation and revocation, connection pooling, subscription quotas, request and spending limits, monitoring, backups, load testing, external security review and directory packaging. No live provider compatibility claim for this version.
