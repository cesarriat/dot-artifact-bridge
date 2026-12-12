> Archivo de v0.8 / v0.8 archive. [Configuración actual / Current setup](CONNECTED.md).

# v0.8 alpha · Private workspaces / Espacios privados

## Español

Esta versión agrega una API REST separada, PostgreSQL y una bandeja de revisión para entornos de prueba. Cada solicitud combina la identidad del token, sus permisos y la pertenencia vigente a la organización y al proyecto. Dos organizaciones pueden tener el mismo proyecto y el mismo ID de contenido. Cada una mantiene su propia cola, decisiones y secuencia.

El panel pide organización, proyecto y un token de acceso temporal de un emisor de pruebas. La sesión permanece en memoria hasta salir o abandonar la página. Al salir se limpia el navegador, sin revocar el token en su emisor. El panel presenta hasta 20 propuestas de otras personas, con su contenido y procedencia. Confirmar una decisión vuelve a consultar la bandeja.

**Límite actual.** El servicio valida tokens firmados. Todavía falta el inicio de sesión interactivo con un proveedor OAuth. No pegar claves de plataforma, claves de administrador ni credenciales del túnel. Usar exclusivamente datos sintéticos y una instancia privada. El contenedor de esta versión no inicia los túneles anteriores. La entrega de eventos de PostgreSQL al Dot sigue pendiente.

## English

This experimental REST resource server uses one configured issuer, audience, RSA verification key and reviewer client. It checks active membership for each request. Use a dedicated test database and synthetic fixtures. The local review UI at / keeps the access token in memory, with no third-party assets. Sign-out clears client state only. The v0.7 SQLite delivery worker is separate and cannot dispatch PostgreSQL rows.

### Reproduce the CI environment

Use an isolated PostgreSQL 16 database. A migration owner creates the dedicated login role bridge_app without superuser, inherited administrative memberships, schema ownership or BYPASSRLS. Assign its password outside the repository. Run [the migration](../deploy/workspaces.sql) once as a separate privileged migration account. Provision grants separately as an authorized database operator with access to the membership table under RLS. CI uses an ephemeral PostgreSQL superuser for provisioning only. Never give its credentials to the web app.

Example memberships for an isolated test issuer whose subject identifiers are producer-demo, reviewer-demo and consumer-demo:

```sql
INSERT INTO bridge8.members (tenant, project, actor, permission) VALUES
 ('demo','english-journey','producer-demo','propose'),
 ('demo','english-journey','producer-demo','read'),
 ('demo','english-journey','consumer-demo','read'),
 ('demo','english-journey','consumer-demo','feedback'),
 ('demo','english-journey','reviewer-demo','review'),
 ('demo','english-journey','reviewer-demo','audit');
```

Configure these settings privately. The access token must have typ at+jwt, RS256 signature, matching iss and aud, iat, exp, sub, client_id and space-separated scope. Require short lifetimes at the issuer. Only allow interactive human identities for the review client. The app does not identify whether two different subjects belong to the same person.

| Variable | Meaning |
|---|---|
| BRIDGE_DSN | PostgreSQL connection for bridge_app only. Require verified TLS over networks. |
| BRIDGE_ISSUER | Exact HTTPS issuer |
| BRIDGE_AUDIENCE | Dedicated API audience |
| BRIDGE_PUBLIC_KEY | Public RSA PEM file path inside the service. Keep private signing keys outside it. |
| BRIDGE_REVIEW_CLIENT | Allowed client ID for review and audit |

From the repository root, with settings already supplied:

```sh
python -m pip install '.[hosted]'
python -m uvicorn dot_artifact_bridge.workspaces:factory --factory --host 127.0.0.1 --port 8080 --no-access-log
```

Alternatively build with `docker build -f deploy/Dockerfile -t bridge-workspaces:alpha .`. Inject runtime settings and mount the public key read-only. Bind only to loopback. Open http://127.0.0.1:8080 on that machine. No public service or external identity account is created by these commands.

### API

Prefix all routes with /v8/{tenant}/{project}. Each request requires a bearer token and a matching membership. No client-supplied actor or authorization role. The API accepts the [existing candidate format](SPEC.md). Keep the organization and project with every event ID when deduplicating.

| Method and path | Required scope | Result |
|---|---|---|
| POST /candidates | bridge:propose or bridge:feedback for summaries | Candidate ID and creation flag. Repeated identical content reuses the ID within a workspace. |
| GET /pending | bridge:review | Up to 20 pending candidates excluding own submissions |
| POST /review/{id}/approve or /reject | bridge:review | One decision per record. Only approvals allocate a sequence. |
| GET /published?after=0 | bridge:read | Up to 20 approved records. Advance only after application succeeds. |
| GET /audit | bridge:audit | Latest 50 submission and decision entries |

Review locks the record. A per-project counter serializes publication order. Approved summaries insert event metadata into bridge8.outbox in the same transaction. The application role cannot edit or delete audit entries. The trusted service sets the workspace using transaction-local database settings. RLS helps guard against missing query filters. A compromised service or leaked database credential can set these values. Keep the database and credentials private.

### Remaining work

- Managed sign-in, key rotation, revocation, reviewer MFA policy and HTTPS gateway.
- Scoped MCP adapters and subscription dispatcher with tenant-bound delivery, deduplication and retry. No webhook delivery claim for this version.
- Connection pooling, request limits, backup recovery, monitoring, performance targets, project onboarding and directory submissions.
- Security review before any public deployment. The older local REST app and its unauthenticated review routes must stay isolated.
