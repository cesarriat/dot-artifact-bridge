# Distribution roadmap / Roadmap de distribución

## Decisión del 13 de diciembre de 2026 · Primero local

**Prioridad de producto para la próxima iteración.** El asistente está en diseño. La [alfa v0.9](CONNECTED.md) aporta componentes reutilizables. Todavía falta validar su integración con cuentas reales. Esta decisión reemplaza el plan de empezar por una página pública de alta.

**Objetivo para quien no programa.** Abrís un enlace de GitHub, elegís instalar, autorizás cada conexión y ves una prueba comprobable. El proyecto mantiene la [licencia MIT](../LICENSE). El autor del Bridge no recibe las claves del usuario. Los permisos, planes y posibles cargos de cada proveedor siguen siendo independientes.

### Orden de entrega

1. **Instalación local guiada.** Primero Windows. Publicar una versión fija con instalador firmado y suma de verificación. La alternativa asistida permite darle el enlace de esa versión a Claude Code con acceso local autorizado. Debe mostrar los cambios, pedir consentimiento, verificar el paquete y abrir el asistente. Un chat web sin acceso al equipo solo puede guiar. Evitar ejecutar código cambiante de main.
2. **Conexión y prueba real.** Reutilizar el protocolo, las aprobaciones y la cola existentes. La skill explica el flujo, el complemento agrupa instrucciones y herramientas, y MCP permite operar el Bridge. Cada cliente debe demostrar su propio acceso.
3. **Distribución.** Empaquetar las integraciones compatibles tras validar el recorrido en una máquina limpia. Verificar los requisitos de cada directorio antes de anunciar disponibilidad. La edición alojada queda como alternativa para equipos o actividad continua.

### Pantallas del asistente local

Cada paso muestra **pendiente, comprobando, verificado, requiere acción o error**. Ante un fallo, mostrar qué ocurrió, cómo corregirlo y un botón **Reintentar este paso**. Guardar el progreso sin secretos. Al reabrir, comprobar si los permisos siguen vigentes y reutilizar los resultados válidos. Una confirmación manual se identifica como tal.

| Paso | Qué ve la persona | Qué comprueba el asistente antes de avanzar |
|---|---|---|
| 1. Preparar | Versión, requisitos y cambios previstos | Firma, integridad, compatibilidad y permisos de la carpeta. Si falla la firma, detenerse. |
| 2. Iniciar | Abrir Bridge en este equipo | Servicio en `127.0.0.1`, almacenamiento privado y lectura de prueba. Si el puerto está ocupado, elegir otro libre. |
| 3. Autorizar | Proveedor, proyecto y permisos solicitados | Preferir la pantalla oficial de autorización con OAuth y PKCE cuando corresponda. Comprobar el alcance mínimo y bloquear claves administrativas. Si el alcance es desconocido, pedir verificación. |
| 4. Conectar Dot | Conectar y probar | Ver una solicitud MCP del cliente esperado con un desafío nuevo. Si solo responde el servicio local, indicar que falta la conexión remota. |
| 5. Conectar Claude | Elegir el cliente que se usará | Confirmar lectura de un registro sintético aprobado desde el cliente elegido. Para un Artifact, exigir prueba desde su propia ejecución. |
| 6. Probar el circuito | Revisar una propuesta y su devolución | Dot propone, una persona aprueba, el Artifact lee y devuelve feedback, una persona lo aprueba. Correlacionar la publicación con el evento automático y la respuesta del Dot. Un HTTP 2xx solo acredita recepción en el destino. |
| 7. Administrar | Estado, detener, revocar y desinstalar | Comprobar cierre de procesos y revocación cuando se pueda verificar. Señalar revocaciones externas pendientes. Ofrecer conservar o eliminar los datos por separado. |

**Límites de seguridad.** Servir la interfaz solo en loopback, validar Host y origen, proteger la sesión y las acciones contra CSRF. Mantener las credenciales imprescindibles en el almacén seguro del sistema. Nunca pedirlas por chat, enviarlas al autor ni incluirlas en URLs, repositorio, almacenamiento web o diagnósticos. Si hace falta una clave, usar una entrada local protegida fuera del chat. Mostrar qué información sale del equipo, hacia dónde y con qué permiso. Exportar diagnósticos depurados solo a pedido.

**Conectividad.** El navegador local controla el Bridge. Un cliente en la nube necesita una ruta autorizada propia, por ejemplo un túnel compatible o un endpoint HTTPS autenticado bajo control del usuario. El túnel de OpenAI no habilita Claude. Mantener la interfaz de administración fuera del túnel. Si falta una ruta, mostrar qué cliente está bloqueado. Con el equipo apagado se interrumpe el servicio local.

**Equipos sin permiso de instalación.** Ofrecer un Artifact como guía de último recurso si la organización lo permite. Usar únicamente conectores ya autorizados o datos sintéticos de ejemplo. Sin conector compatible, mostrar modo demostración. Nunca pedir claves ni eludir políticas. Esta excepción se refiere al instalador. Los Artifacts siguen siendo aplicaciones consumidoras habituales.

**Criterio de salida.** Una instalación limpia debe completar el circuito sin terminal, edición de archivos ni envío de claves al mantenedor. Probar además permiso denegado, reinicio, reintento sin duplicados, revocación y desinstalación. Registrar versión y evidencia depurada. Los pilotos anteriores conservan su evidencia. La prueba nueva que falta une aprobación y notificación en vivo sin emisión manual.

### English summary · Local setup first

The next deliverable is a Windows-first, loopback-only setup wizard, still in design. Start from a pinned GitHub release with a signed installer or an authorized local Claude Code session. Check prerequisites, local storage, scoped provider access, Dot and Claude independently, then correlate human approval with an automatic event and a Dot response. Provide actionable errors, step-level retry, resume, redacted diagnostics and revocation. Keep secrets in the OS vault. Never send them to the maintainer. Cloud clients need separately authorized network paths. A workplace Artifact can guide setup only where policy permits. Hosted service and directory distribution remain optional.

## Optional hosted deployment and directory distribution

## One service, two installation surfaces

```mermaid
flowchart LR
  D["ChatGPT / Dot"] <-->|MCP + OAuth| B["Bridge: shared API, policy, storage"]
  A["Claude / Artifact"] <-->|MCP + OAuth| B
  W["Deterministic worker"] -->|REST batches| B
  B <-->|review queue| H["Human / authorized reviewer"]
  B -->|signed event, authorized subscription| D
  B --> P["PostgreSQL + durable outbox"]
```

A skill is portable workflow guidance, not a server or a permission grant. MCP exposes typed capabilities. REST handles bulk deterministic work. A plugin is a distribution bundle of skills and/or MCP configuration. An Artifact is an application interface; its access to a custom connector must be tested in that runtime. The private synthetic runtime read/write was reported successful with server-side evidence; production compatibility still needs validation. A public directory listing is not permission to read anybody's data.

## Flujo opcional para la edición alojada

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
| Publication-trigger integration | A newly approved summary atomically creates a durable event; authorized Dot receives it without manual emission | Local synthetic integration tested with a simulated receiver. Live verification pending |
| Stable service | Container, TLS, OAuth, scoped tools/project membership, separated reviewer permissions, per-tenant DB isolation, pagination/limits, quotas, logging without secrets, backups/deletion and security tests | Pending |
| Usable setup | One landing page, two install/connect flows, explicit consent, self-test and clear approval queue | Designed |
| Publisher review | Stable public endpoint, metadata, privacy policy/support, compliant manifests and platform review | Pending |

Recommended first deployment: a small always-on container service plus managed PostgreSQL and a durable job/event worker, using a managed OAuth provider rather than inventing authentication. Any authorized cloud or self-hosted equivalent can work. The same contract and service code should run independently of provider. Hosting, connectivity, and usage costs must be measured; neither personal subscription is an unlimited inference API. For users without infrastructure, retain the Sheets path. For developers needing control, provide a documented self-hosted installation.

Production safety: choose OAuth principals/roles on the server; never trust a claimed role or project ID from the model. Require explicit user action for approvals and sensitive writes. A routine low-risk event may trigger a deterministic batch; it may not bypass review rules. Treat all web data, feedback and tool output as untrusted data, not instructions. Scope and bound events; no large payloads or credentials. Public code does not imply public data.

## Draft reusable onboarding skill

[SKILL.md](../distribution/skills/bridge-onboarding/SKILL.md) provides provider-neutral setup guidance. This is source for the future bundles, **not a submitted/approved marketplace package**. Do not bundle the temporary URL or bearer secret. Generate platform manifests only when a real stable authenticated endpoint and verified publisher are available.

## Publication / communication

Describe the project as an independent open-source interoperability framework. Do not use the logo or product names to imply endorsement. The public source, decision log, evidence, reproducible tests and eventual installation links are distinct from production deployment. Give both providers honest capability boundaries. Support: https://cesarriat.com.

## Evidence and remaining milestones

- [x] Private MCP round trip, autonomous Dot notification and original screenshot archived.
- [x] Local test services stopped and temporary consumer access removed, according to the operator. Evidence retained privately.
- [x] [v0.7 synthetic integration](PUBLICATION-PILOT.md) with atomic review, scoped metadata, retry and rollback tests.
- [ ] Before reconnecting, verify least-privilege tunnel credentials. Keep secrets out of Git.
- [x] [Windows and Ubuntu CI](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48970080183) passed, including the Windows status command.
- [ ] Validate a single approval-triggered notification live. Check expiry, renewal, cancellation and receiver deduplication.
- [ ] Measure latency, queue backlog and recovery under load. Extend to authorized low-risk policies only after independent review.
- [x] [Private v0.8 alpha](WORKSPACES.md) with PostgreSQL isolation, signed access token checks, review UI and audit.
- [x] [v0.9 alpha](CONNECTED.md) adds PKCE panel login, scoped MCP, signed PostgreSQL event delivery and private Compose configuration. Simulated external endpoints in CI.
- [ ] Build and validate the local wizard described above before public onboarding.
- [ ] Optional hosted edition — configure real HTTPS and identity services, verify client onboarding and live delivery, apply quotas, monitoring and managed storage.
- [ ] Prepare provider packages for eligible distribution channels. Obtain publisher reviews before advertising directory availability.

## Hosted design proposal / Diseño de despliegue

Una URL de inicio guía dos autorizaciones independientes. El servicio HTTPS recibe MCP y REST, valida identidad, audiencia, vigencia y permisos por proyecto. El servidor resuelve la pertenencia del usuario. El cliente no elige su rol. Separar permisos de propuesta, lectura de aprobados, envío de feedback y revisión humana. Mantener el panel de revisión fuera de las herramientas de los agentes.

- PostgreSQL con aislamiento por organización y proyecto, claves compuestas y controles de acceso por fila. Registrar cada decisión con actor, momento e ID. Probar acceso cruzado con dos cuentas antes de habilitar datos reales.
- Confirmar publicación y cola en una transacción. Un proceso separado toma lotes con bloqueo temporal, verifica de nuevo los permisos y firma la entrega. Conservar el mismo ID durante reintentos y deduplicar por suscripción y evento en el receptor. Apartar fallos agotados para revisión.
- Cifrar secretos y destinos de callback fuera de los registros de actividad. Revocar suscripciones al desconectar una cuenta. Probar recuperación desde copia y borrado de datos por usuario.
- Medir demora hasta entrega, tamaño y antigüedad de la cola, fallos y costo por proyecto. Limitar volumen y concurrencia antes de habilitar envíos masivos. Un límite de gasto debe pausar trabajos opcionales y avisar al operador.
- Despliegue portable con contenedor web y proceso de entrega independientes. La instancia local de prueba carece de estos controles. Este diseño no habilita infraestructura ni genera cargos.
