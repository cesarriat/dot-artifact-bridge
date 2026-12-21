# Distribution roadmap / Roadmap de distribución

[Estado actual y siguiente tarea](../STATUS.md) · Este documento detalla el plan técnico y los antecedentes.

## Ruta vigente · 20 de diciembre de 2026

El punto de entrada es [START-HERE.md](../START-HERE.md). La persona llega con su aplicación, describe lo que quiere intercambiar y conserva el control sobre cada publicación.

| Orden | Entrega | Estado y criterio de cierre |
|---|---|---|
| 1 | Descarga pública | [Revisar propuestas 0.1.0](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/review-ui-v0.1.0). Windows y Mac Apple Silicon descargados sin sesión y comparados con los originales en [Actions](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50204337988). Sin firma digital. |
| 2 | Entrada desde cualquier chat | Guía única con rutas según cliente, instalación previa y objetivo. |
| 3 | Skill | Instrucciones de detección incluidas en la Skill, el plugin y la extensión. El comportamiento conversacional depende del cliente. |
| 4 | Instalación conjunta | [Windows x64 0.1.5](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/bridge-projects-v0.1.5) · [Pruebas](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/50660042348). Firma e instalador conjunto para Mac pendientes. |
| 5 | Conectores | [Entrega al buzón comprobada](EVIDENCE.md#projects-2026-12-20). Dos tareas configuradas según el operador. La ruta asistida depende del navegador y del equipo activo. |
| 6 | Portada | Completada en ambos idiomas. Descarga directa, alcance, casos, economía y enlaces técnicos. |
| 7 | Directorios | Requisitos revisados. Sin envío ni aprobación documentados. |

## 5. Automatizar conectores para proyectos propios

**Decisión pendiente.** Evaluar con el titular, en privado, si la operación sin navegador ni notebook encendida será parte del proyecto o una implementación de consultoría. No iniciar el despliegue ni contratar infraestructura antes de esa decisión.

**Punto de partida.** El [piloto privado v0.7](PUBLICATION-PILOT.md) ya completó propuesta del Dot, aprobación local, lectura y respuesta del Artifact, aprobación del resumen y aviso autónomo al Dot. Conservar esa evidencia sintética. No repetir los pilotos de Sheets, eco ni evento manual. Bridge Projects guarda sus propios esquemas en una base diferente. La ventana actual publica localmente sin emitir eventos v0.7.

**Objetivo.** Desde cualquiera de los dos chats, conectar un proyecto elegido y su destino con el mínimo de pasos humanos. Una instalación local, una suscripción y una importación son estados distintos.

1. **Inventario de solo lectura.** Detectar por separado herramientas del Dot, del Artifact y de los clientes locales. Clasificar cada capacidad como disponible, ausente o desconocida. Reutilizar permisos vigentes y omitir pasos resueltos. Ante falta de acceso, indicar el componente exacto.
2. **Vinculación.** Elegir proyecto y destino. Preparar el mapeo de campos sobre una copia del Artifact, conservando el original. Reutilizar el transporte autorizado compatible. Si hace falta acceso remoto, pedir consentimiento antes de exponer un servicio. Credenciales de mínimo privilegio en el equipo del usuario. Rechazar claves de administración. Ningún secreto en chat, repositorio o registros.
3. **Permisos y entrega.** Dot propone, el consumidor lee solo lo aprobado de su proyecto y puede proponer respuestas pendientes. La revisión queda fuera del MCP. Adaptar la cola transaccional de v0.7 al contrato de Projects. Enviar solo identificadores y secuencia después de aprobar. Validar destino y firma, renovar suscripciones y deduplicar por evento y proyecto. Reintentos limitados. Ante desconexión conservar el cursor hasta aplicar con éxito.
4. **Salida segura.** Mostrar estado por componente y último recibo sin datos privados. Permitir desconectar, cancelar suscripción y revocar credenciales temporales sin borrar proyectos.
5. **Cierre de esta etapa.** Automatizar pruebas de aislamiento de dos proyectos, rechazo sin evento, reintentos sin duplicados y reanudación. Solo queda por demostrar la vinculación desde la nueva instalación con un proyecto elegido. Registrar por separado los resultados locales y los de cada cliente remoto. Evitar pedir al usuario demostraciones ya archivadas.

**Responsables.** ChatGPT mantiene contrato, paquetes, guía y automatización de entrega. Claude prepara integración de escritorio y adaptador de destino en etapas separadas. El usuario elige destino, autoriza accesos y decide sobre sus propuestas. Miniweb, arquitectura empresarial y servicios de consultoría quedan para después.

**Decisiones de compatibilidad.** [MCP local](https://developers.openai.com/codex/mcp), [acceso del Dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [distribución de escritorio](https://developers.openai.com/plugins/deploy/desktop-only), [MCP Events](https://developers.openai.com/plugins/build/mcp-events) y [conectores de Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them). Un proceso local por STDIO no proporciona por sí solo una suscripción HTTP ni vincula dos cuentas.

### Transporte para proyectos

Decisión del 19 de diciembre de 2026. Mantener el uso local por defecto. La instalación no abre puertos. Para conectar servicios remotos se requiere consentimiento explícito, la computadora encendida y el proceso del Bridge disponible.

- **Dot.** La [guía del Dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) describe tareas locales delegadas. Los [plugins locales](https://developers.openai.com/plugins/deploy/desktop-only) requieren conversaciones locales. Ninguna de esas capacidades acredita una suscripción directa del Dot al MCP local. Para el modo avanzado se propone reutilizar el túnel privado de OpenAI con permisos mínimos. El recorrido con clave restringida sigue pendiente.
- **Artifact.** La [guía de Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them) no confirma acceso directo al MCP local del escritorio. Para uso continuado se propone un conector HTTPS autenticado con dirección estable bajo control del operador. Reservar Quick Tunnel para pruebas temporales. No exponer herramientas de revisión.
- **Usuario final.** Un cliente de escritorio conectado solo acredita esa sesión. Mostrar por separado Dot y Artifact, con estado desconocido hasta observar cada uno. La ruta automática para ambos sigue en desarrollo. El servicio alojado y la miniweb quedan fuera de esta entrega.

### Cola local de Projects

[Implementación](../src/dot_artifact_bridge/project_relay.py) y [pruebas](../tests/test_project_relay.py). Código fuente independiente del instalador publicado. No hay activación automática. El inventario clasifica listas de herramientas proporcionadas por el cliente. No descubre clientes por sí solo ni comprueba permisos efectivos.

Una vinculación local explícita admite una suscripción por proyecto. Al aprobar desde la ventana existente, SQLite registra el evento en la misma transacción. Se omiten registros anteriores, pendientes y rechazados. El evento nuevo `bridge.project.published` cubre cualquier publicación del proyecto vinculado. El evento de feedback del piloto v0.7 conserva su comportamiento.

El cuerpo firmado lleva identificadores, hora y secuencia, sin valores de la propuesta. El adaptador debe comprobar el destino, imponer un tiempo de espera menor a 60 segundos y proporcionar el envío. Hay cinco intentos como máximo, con espera progresiva. Un fallo persistente bloquea la fila y las siguientes hasta intervención. Un 2xx acredita recepción HTTP. Si se pierde la respuesta, el mismo ID puede llegar de nuevo. El receptor debe deduplicar antes de aplicar y guardar su cursor solo tras una aplicación satisfactoria.

Desconectar elimina la vinculación y su cola local, conserva las publicaciones y no cancela envíos ya iniciados. Faltan la baja remota, la renovación, el receptor y la integración con el instalador. No ejecutar esta primera versión sobre proyectos reales.

**Evidencia local.** Python 3.12 en Linux, con datos sintéticos y envío simulado. Pasaron 12 pruebas de Projects, incluidas 8 nuevas, y 12 pruebas de eventos. La comprobación de paquetes existentes pasó. No se ejecutaron clientes remotos ni se cambió el instalador.

```sh
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*project*.py'
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*event*.py'
python scripts/package_onboarding.py --check
```

### Directorios oficiales

Revisión del 20 de diciembre de 2026. La descarga de GitHub y el catálogo propio de Claude Code se mantienen disponibles de forma independiente.

- **Claude.** El [directorio de conectores](https://claude.com/docs/connectors/building/submission) dejó de aceptar MCPB locales independientes. Preparar una carpeta de plugin con servidor local y Skill de Projects. El [catálogo actual](../.claude-plugin/marketplace.json) ofrece `bridge-onboarding`, que solo guía la instalación. Evitar enviar ese paquete como si incluyera Projects. Revisar manifiesto, licencia, README, instalación y permisos según la [lista oficial](https://claude.com/docs/plugins/pre-submission-checklist). Validar la carpeta con Claude Code y después desde el [portal](https://claude.ai/directory/manage). [La validación precede al envío](https://claude.com/docs/plugins/submit). La aprobación y publicación requieren evidencia independiente.
- **OpenAI.** La [ruta de escritorio con MCP local](https://developers.openai.com/plugins/deploy/desktop-only) exige ser socio aprobado para enviar el plugin. No consta esa habilitación. Mantener la instalación directa y separar la elegibilidad del funcionamiento del complemento privado.
- **Registro.** Para cada proveedor guardar versión, carpeta y commit, resultado de validación, fecha de envío, decisión y URL pública cuando corresponda. Una publicación en un directorio tampoco acredita que un Dot y un Artifact compartan acceso al servidor.

## Antecedentes y pilotos · 16 de diciembre de 2026

**Decisión de integración.** El conector privado de datos usará [v0.7 con SQLite](PUBLICATION-PILOT.md) para un único espacio de trabajo y datos sintéticos. El cliente Dot entra por túnel privado. El Artifact usa su conector autenticado en la misma base. El servidor genérico de la demo queda limitado a localhost. [PostgreSQL v0.9](CONNECTED.md) queda para evaluar la edición alojada con identidad real y HTTPS estable.

**Distribución actual.** [Bridge Local](INSTALL.md) prepara el MCP local. En Linux, Codex descubrió cinco herramientas y el operador informó que Claude Code instaló el plugin. La conexión de los clientes en la nube todavía requiere configuración y permisos por separado.

**Resultado del [piloto v0.7](PUBLICATION-PILOT.md).** El operador reportó una prueba privada con datos sintéticos. Al aprobar el resumen, el Bridge emitió un evento y el Dot informó el ID del evento, el registro y la secuencia 2 sin otro pedido. El operador informó el cierre de los accesos temporales. La prioridad es facilitar la configuración con permisos mínimos.

**English.** The operator reported a private synthetic run. Approving the summary triggered one event. The Dot reported the matching event ID, record ID and sequence 2 without another prompt. The operator reported credential revocation and shutdown. Next, check audit history and least-privilege setup. Hosted PostgreSQL remains a separate candidate.

Avanzar de a un componente por vez. La miniweb se evaluará después del plugin, únicamente si queda un problema concreto de instalación.

| Orden | Trabajo | Verificación mínima |
|---|---|---|
| 1 · Skill | Se actualizó la [guía de conexión](../distribution/skills/bridge-onboarding/SKILL.md) y se contrastó con el código. Falta observar su uso en un cliente compatible. | Observar la lectura del estado en la misma sesión del piloto. |
| 2 · MCP | Usar el piloto de publicaciones v0.7 y verificar el permiso mínimo del túnel. | Comprobar únicamente la operación que haya cambiado o carezca de evidencia en la versión elegida. |
| 3 · Plugin | Plugin local con MCP preparado. La integración remota pública queda pendiente. | Verificar que el paquete carga y permite una consulta de lectura autorizada. Registrar por separado la publicación en directorios. |

Antes de pedir una prueba, consultar la [bitácora](ENGINEERING-LOG.md). Conservar el resultado de v0.7 y verificar solo los cambios pendientes.

**English summary.** Install the Skill or plugin and reuse an authorized MCP connector. Verify only changed or unproven behavior. Revisit a local wizard only if installation friction remains.

## Idea postergada · Asistente local opcional

Conservar este diseño como referencia. No condiciona la distribución del plugin. Si se justifica, ofrecer una versión firmada desde GitHub y asistencia opcional con Claude Code autorizado en el equipo.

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

**Criterio de salida.** Una instalación limpia debe completar el circuito sin terminal, edición de archivos ni envío de claves al mantenedor. Probar además permiso denegado, reinicio, reintento sin duplicados, revocación y desinstalación. Registrar versión y evidencia depurada. Los pilotos anteriores conservan su evidencia. El piloto v0.7 cubrió la notificación automática tras la aprobación. Queda evaluar la instalación completa sin terminal.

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

## OpenAI: future public MCP plugin

- Package the shared skill, a stable remote Streamable HTTP MCP URL, metadata, and icon in the supported plugin ZIP format. OpenAI supports skills + MCP and an onboarding skill.
- Use OAuth 2.1 with per-user identity, least-privilege scopes, HTTPS discovery and supported client registration. A fixed bearer token/API key is **not** supported for public remote plugin submissions. The private Secure MCP Tunnel is for development and does not meet the public endpoint requirement.
- Verify publisher identity and domain, upload, connect/scan tools, resolve findings, submit for review and publish only after acceptance. OpenAI supports one connected server per plugin. No secret in ZIP or Git.
- MCP Events. Reuse the private pilot findings and validate renewal, cancellation and deduplication in the target deployment.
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
| Publication-trigger integration | Local approval triggers delivery and a matching Dot response | [Operator-reported private run](PUBLICATION-PILOT.md), first attempt successful |
| Stable service | Container, TLS, OAuth, scoped tools/project membership, separated reviewer permissions, per-tenant DB isolation, pagination/limits, quotas, logging without secrets, backups/deletion and security tests | Pending |
| Usable setup | One landing page, two install/connect flows, explicit consent, self-test and clear approval queue | Designed |
| Publisher review | Stable public endpoint, metadata, privacy policy/support, compliant manifests and platform review | Pending |

Recommended first deployment: a small always-on container service plus managed PostgreSQL and a durable job/event worker, using a managed OAuth provider rather than inventing authentication. Any authorized cloud or self-hosted equivalent can work. The same contract and service code should run independently of provider. Hosting, connectivity, and usage costs must be measured; neither personal subscription is an unlimited inference API. For users without infrastructure, retain the Sheets path. For developers needing control, provide a documented self-hosted installation.

Production safety: choose OAuth principals/roles on the server; never trust a claimed role or project ID from the model. Require explicit user action for approvals and sensitive writes. A routine low-risk event may trigger a deterministic batch; it may not bypass review rules. Treat all web data, feedback and tool output as untrusted data, not instructions. Scope and bound events; no large payloads or credentials. Public code does not imply public data.

## Bridge onboarding · Skill source

[SKILL.md](../distribution/skills/bridge-onboarding/SKILL.md) covers read-only checks, resuming from existing evidence and identifying which actions each connector supports.

> Revisá mi conexión al Dot Artifact Bridge. Usá la evidencia existente, sin escribir ni activar tareas. Decime solo qué falta.

> Check my Dot Artifact Bridge connection. Reuse existing evidence, avoid writes and subscriptions, and tell me only what is missing.

Use these prompts with the instructions loaded in the intended client. A link alone grants no access. For the instructions-only package see [installation](INSTALL.md). Never distribute a private connector ID, temporary URL or bearer secret.

## Publication / communication

Describe the project as an independent open-source interoperability framework. Do not use the logo or product names to imply endorsement. The public source, decision log, evidence, reproducible tests and eventual installation links are distinct from production deployment. Give both providers honest capability boundaries. Support: https://cesarriat.com.

## Evidence and remaining milestones

- [x] Private MCP round trip, autonomous Dot notification and original screenshot archived.
- [x] Local test services stopped and temporary consumer access removed, according to the operator. Evidence retained privately.
- [x] [v0.7 synthetic integration](PUBLICATION-PILOT.md) with atomic review, scoped metadata, retry and rollback tests.
- [ ] Before reconnecting, verify least-privilege tunnel credentials. Keep secrets out of Git.
- [x] [Windows and Ubuntu CI](https://github.com/cesarriat/dot-artifact-bridge/actions/runs/48970080183) passed, including the Windows status command.
- [x] One approval-triggered live notification reported.
- [ ] Verify cancellation, repeated renewals across outages and receiver deduplication.
- [ ] Measure latency, queue backlog and recovery under load. Extend to authorized low-risk policies only after independent review.
- [x] [Private v0.8 alpha](WORKSPACES.md) with PostgreSQL isolation, signed access token checks, review UI and audit.
- [x] [v0.9 alpha](CONNECTED.md) adds PKCE panel login, scoped MCP, signed PostgreSQL event delivery and private Compose configuration. Simulated external endpoints in CI.
- [x] Update the onboarding instructions and check them against the existing MCP source.
- [x] Distribute the instructions-only plugin and Skill on GitHub.
- [x] Operator reported temporary connector removal, shutdown and credential revocation.
- [ ] Review organization activity privately and clean up obsolete local credential copies.
- [ ] Optional hosted edition — configure real HTTPS and identity services, verify client onboarding and live delivery, apply quotas, monitoring and managed storage.
- [ ] Prepare provider packages for eligible distribution channels. Obtain publisher reviews before advertising directory availability.

## Hosted design proposal / Diseño de despliegue

Una URL de inicio guía dos autorizaciones independientes. El servicio HTTPS recibe MCP y REST, valida identidad, audiencia, vigencia y permisos por proyecto. El servidor resuelve la pertenencia del usuario. El cliente no elige su rol. Separar permisos de propuesta, lectura de aprobados, envío de feedback y revisión humana. Mantener el panel de revisión fuera de las herramientas de los agentes.

- PostgreSQL con aislamiento por organización y proyecto, claves compuestas y controles de acceso por fila. Registrar cada decisión con actor, momento e ID. Probar acceso cruzado con dos cuentas antes de habilitar datos reales.
- Confirmar publicación y cola en una transacción. Un proceso separado toma lotes con bloqueo temporal, verifica de nuevo los permisos y firma la entrega. Conservar el mismo ID durante reintentos y deduplicar por suscripción y evento en el receptor. Apartar fallos agotados para revisión.
- Cifrar secretos y destinos de callback fuera de los registros de actividad. Revocar suscripciones al desconectar una cuenta. Probar recuperación desde copia y borrado de datos por usuario.
- Medir demora hasta entrega, tamaño y antigüedad de la cola, fallos y costo por proyecto. Limitar volumen y concurrencia antes de habilitar envíos masivos. Un límite de gasto debe pausar trabajos opcionales y avisar al operador.
- Despliegue portable con contenedor web y proceso de entrega independientes. La instancia local de prueba carece de estos controles. Este diseño no habilita infraestructura ni genera cargos.
