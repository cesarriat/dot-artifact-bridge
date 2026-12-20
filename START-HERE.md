# Bridge Projects · Empezá con tu proyecto

Pegá el enlace de esta guía en ChatGPT o Claude junto con una frase sobre tu aplicación. Podés empezar desde cualquiera de los dos. Para usar las herramientas locales necesitás un cliente compatible en tu computadora.

> Leé https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/START-HERE.md y guiame en español. Ya tengo una aplicación de presupuestos. Quiero comparar precios de materiales entre proveedores. Detectá qué tengo disponible y ayudame con el siguiente paso sin cambiar mi aplicación.

Cambiá el ejemplo por tu objetivo. Si tu chat no abre enlaces, adjuntá esta guía. Ninguna descarga requiere una cuenta de GitHub.

**Para instalar con ayuda, sugerimos Claude Desktop si ya lo usás.** También podés seguir en tu chat actual. Copiá el mensaje de esta guía antes de cambiar de aplicación. El asistente debe indicarte un solo paso por vez y decirte qué resultado traer de vuelta.

### Ejemplo · tengo un Artifact y me falta el Dot

1. En Claude, pedí «Conservá mi Artifact. Usá un ejemplo ficticio para identificar los campos que necesita y preparame el mensaje para ChatGPT». Si Claude no ve tu Artifact, describí un elemento de ejemplo.
2. Entrá en [Dots de ChatGPT](https://chatgpt.com/dots). Si tu cuenta ofrece la opción, seguí la configuración. Si ya existe un Dot adecuado, usalo. Si no aparece la opción, seguí con el diseño local y dejá pendiente el acceso del Dot.
3. Pegá el mensaje de Claude. Por ejemplo, «Para mi Artifact de eventos, prepará un ejemplo ficticio con nombre, fecha y fuente. Identificá qué acceso tenés al proyecto. No guardes ni apruebes datos».
4. Volvé a Claude con los campos y el estado del acceso. El siguiente paso es comparar el ejemplo con una copia del Artifact. El intercambio manual de un ejemplo todavía no activa una sincronización.

### Cómo saber si ya funciona con tu Artifact

- **Configurado.** El cliente aparece en Bridge Projects. Esto solo indica que existe la configuración local.
- **Acceso comprobado.** El Dot identifica el proyecto real y puede proponer registros. La copia del Artifact, desde su propia interfaz, puede consultar las publicaciones de ese mismo proyecto. Un chat de Claude o una sesión de Codex por separado no acreditan esos permisos.
- **Intercambio real.** El Dot deja pendiente un elemento que te sirva. Revisalo y aprobalo si corresponde. La copia del Artifact debe mostrarlo una sola vez con el mismo ID y secuencia. Si ya existe ese registro, reutilizalo.
- **Si falta acceso**, conservá el borrador y anotá qué lado no ve el proyecto. No instales de nuevo ni uses el conector sintético. El instalador local por sí solo no agrega un conector remoto.

## ¿Qué tenés hoy?

El proyecto de Bridge define qué información querés compartir. Un proyecto vacío en esta computadora no dice nada sobre tus cuentas. Para trabajar solo en local podés empezar sin Dot ni Artifact.

| Si ya tenés… | Próximo paso para usar ambos |
|---|---|
| Ninguno | Describí tu objetivo en el chat que tengas abierto. Empezá por el Dot en ChatGPT o por el Artifact en Claude. |
| Solo un Dot | En Claude, pedí una interfaz que use los campos que propone tu Dot. |
| Solo un Artifact | En ChatGPT, pedí un Dot que proponga los campos que necesita una copia de tu Artifact. |
| Ambos | Conservá los dos. Pedí que comparen los campos y revisen los permisos de cada lado. |
| No estás seguro | Pedí un chequeo de solo lectura. Si el chat no ve la otra cuenta, te preguntará qué existe. |

**Mensaje para empezar desde cualquier chat**

> Quiero conectar mi proyecto con un Dot y un Artifact. Revisá solo lo que puedas ver desde esta sesión. Indicame qué existe, qué falta y qué no podés comprobar. Preguntame solo lo que falte y dame el siguiente paso con el texto exacto para pegar en el otro chat.

**Si usás Claude Desktop para guiarte**, leé esto antes de cerrarlo. Salí desde el ícono junto al reloj, elegí **Conectar** junto a Claude Desktop en Bridge Projects y volvé a abrir Claude. Pedile que busque tu proyecto. No hace falta dar control completo del equipo. Una configuración local no confirma acceso desde el Dot o el Artifact.

## Elegí solo lo que te falta

### Windows de 64 bits · Instalación local recomendada

[Descargar Bridge Projects 0.1.0 para Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/BridgeProjects-0.1.0-Windows.exe) · [SHA-256](https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v0.1.0/SHA256SUMS.txt)

1. Abrí el instalador. Incluye el servidor MCP, la Skill, Python y **Revisar propuestas**. La descarga es pública. Windows puede mostrar una advertencia porque el archivo carece de firma digital.
2. En **Bridge Projects**, elegí la aplicación que querés configurar y tocá **Conectar**. Si usás Claude Desktop, cerralo primero. Volvé a abrir la aplicación elegida.
3. Describí el proyecto en tu asistente local. Para aprobar o rechazar, abrí **Revisar propuestas** desde el escritorio.

Si ya tenés el proyecto, pedí que lo busque. Una conexión local no habilita automáticamente un Dot de ChatGPT ni un Artifact de Claude.

### Si ya tenés Bridge Projects o elegís otra instalación

- **Ya usás Bridge Projects.** Pedile al asistente que busque tu proyecto por nombre. Si lo encuentra, seguí con ese proyecto.
- **Usás Claude Desktop.** [Descargá la extensión experimental](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects.mcpb). Conservá el archivo entero. En Configuración → Extensiones → Configuración avanzada → Instalar extensión, elegí el archivo. Requiere compatibilidad con MCPB 0.4 y uv. Incluye las instrucciones y el servidor local.
- **Usás Claude Code o Codex CLI.** [Descargá el plugin](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects.zip). Requiere Python 3.12 o superior. Extraé la carpeta y en Windows abrí `setup-windows.cmd`. En otros sistemas seguí la [guía de instalación](https://github.com/cesarriat/dot-artifact-bridge/blob/main/docs/PROJECTS.md).
- **Solo necesitás las instrucciones.** [Descargá la Skill](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/downloads/bridge-projects-skill.zip) si tu cliente permite importarla. Por sí sola puede guiarte. Para guardar propuestas necesitás el servidor.
- **Estás en otro chat, un Dot o un Artifact.** Podés diseñar el proyecto acá. Para guardar datos, el asistente debe tener acceso a Bridge Projects en esa sesión. Instalar la extensión en otra aplicación no le da acceso a este chat.

## Tu primera propuesta

1. Describí qué querés comparar. Revisá los campos que sugiere el asistente y confirmá si querés guardar el proyecto local.
2. Pedile que proponga un dato de prueba. Por ejemplo, “Proponé cemento a 10 USD de Proveedor A el 17 de diciembre de 2026”. Usá datos ficticios o no sensibles.
3. Con el instalador único, abrí **Revisar propuestas** y saltá al paso 4. Si usaste otra instalación y te falta la ventana, descargá **Revisar propuestas** para [Windows](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-Windows.exe) o [Mac con Apple Silicon](https://github.com/cesarriat/dot-artifact-bridge/releases/download/review-ui-v0.1.0/RevisarPropuestas-0.1.0-macOS.dmg). Es una aplicación aparte. Incluye Python. Los instaladores están sin firmar y el sistema puede advertírtelo. [Versión y sumas de control](https://github.com/cesarriat/dot-artifact-bridge/releases/tag/review-ui-v0.1.0).
4. Elegí el proyecto, abrí **Pendientes** y decidí. Solo vos aprobás. Después pedile al asistente que lea lo publicado. Esa lectura confirma la publicación local. La importación en tu aplicación requiere una integración adicional.

## Instrucciones para el asistente / Assistant instructions

## Starting from ChatGPT, a Dot, Claude or an Artifact

For setup, separate three questions. Which Bridge project is intended? Does the user already have a Dot? Does the user already have an Artifact? Mark each as observed, reported, missing or unknown. Keep runtime access separate. Never infer absence from an unavailable tool, or remote access from a local configuration. Recognize the current runtime only if identified. Reuse the user's answers, names and prior progress. Do not ask for an account login, full computer control, a tunnel or a key to inventory these items.

- Inspect available tools read-only. If a project is requested and list_projects is available, match locally without displaying unrelated names. A successful empty result means no local project in this profile. An error or inaccessible tool means unknown. Reuse a match with get_project. When missing, first agree on the goal and minimum fields. Offer creation only with authorization. Without tools, prepare a draft and label it unsaved.
- If unknown, ask one compact question about only missing facts. Example in Spanish: “¿Ya tenés un Dot, un Artifact, ambos o ninguno?” Only ask about the pair when the user wants the cross-app workflow. Local-only use needs neither.
- Neither exists: start in the current client. In ChatGPT help define a Dot that proposes records. In Claude help draft an Artifact that reads approved records. Then hand off the missing side.
- Dot only: keep the Dot. Give a prompt for Claude to prepare an Artifact using the agreed fields. Artifact only: keep the original untouched. Give a prompt for ChatGPT to configure a Dot to propose the required fields.
- Both exist: do not recreate either. Map fields to a copy and check tool availability separately in the Dot and in the Artifact runtime. The Projects installer alone cannot connect them. If remote access is unavailable, specify the missing connector and stop before any transmission.
- Give exactly one next action and its expected result. For a handoff state where to paste it and provide a ready-to-copy prompt with the agreed goal, schema, existing assets and next step. Omit secrets, paths and record contents. Never claim creation, delivery or approval without a result. Never approve.
- For Windows local setup prefer the unified installer. If Claude Desktop is open and must close, first give the entire restart instruction: quit Claude from the system tray, select Connect beside Claude Desktop in Bridge Projects, reopen Claude and ask it to look up the named project. Do not close the controlling app yourself. Do not reinstall or reconnect already configured clients.
- Offer Claude Desktop as an optional installation guide when available, including if the user starts in ChatGPT. Stay in the current client if preferred. Never require computer control. Before switching or restarting, leave a short resume message. After a handoff request only the actual result or first blocker.
- Existing Artifact, no Dot: ask what one new item should look like, using a fictitious example if the schema is unknown. Preserve the original. Send the user to https://chatgpt.com/dots if available on their account. Reuse any suitable existing Dot. Write the exact prompt in their language, replacing placeholders with confirmed information. Example: “Para mi Artifact de eventos proponé una ficha ficticia con nombre, fecha y fuente. Primero comprobá si tenés acceso al proyecto de Bridge. Si falta, mostrame solo el borrador y el acceso pendiente. No escribas ni apruebes nada.” Ask them to return only the fields and access status to Claude. If Dots are unavailable, continue planning locally and mark remote setup pending.
- Existing Dot, no Artifact: prepare a Claude prompt for a new private Artifact with the agreed fields, displaying only approved data. If no connector is available, use a clearly labeled sample. Return the expected fields and access status to the Dot. Never mark a sample as a live import.

Respond in the user's language. For a new Windows x64 local setup, prioritize the unified installer above and skip separate packages. Read [the Bridge Projects guide](https://raw.githubusercontent.com/cesarriat/dot-artifact-bridge/main/projects/skills/bridge-projects/SKILL.md) if accessible. Use the capabilities visible in this session. When the project tools are available, start with a read-only project lookup for the requested project. Otherwise ask only for the missing client and operating system information, then offer the one applicable route above. If the user wants a cloud Dot and Artifact, explain the connector gap before offering local downloads. Never ask for secrets or make changes during discovery. Never claim a scheduled task, import or cloud connection from a local installation.

[Estado y próximas tareas](https://github.com/cesarriat/dot-artifact-bridge/blob/main/STATUS.md) · [Plan de distribución y conectores](https://github.com/cesarriat/dot-artifact-bridge/blob/main/docs/DISTRIBUTION.md)
